"""Build and qualify Bomberman's movement revisions against their frozen predecessors."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / 'artifacts/near-completion-full29-20261213-r8-v5'
R8 = '7d1633947d82f897fba51fefabd34bb8afe40af51fea4ebcceaa3afe94ba50c5'
R9 = '080b59b324bc427607e31ecffdd766e87a83321f29947a117b4929d2c521a38d'
R9_CAPTURE = ROOT / 'artifacts/bomberman-r9-20261214'
R10 = '35893dacaae3537f8531e7bd1d2ce70f29a7f0dff9895b107044c8755dbba55d'
R10_CAPTURE = ROOT / 'artifacts/bomberman-r10-20261215'
R11 = '127819264b5964e6567b1322faf95052e46c9e6d8cd95c2fc4794d818f0d116b'
R11_CAPTURE = ROOT / 'artifacts/bomberman-r11-20261215'
R12 = '9cd908f9b8c03e040e692e0190d40c20556af3ee73b6cf92efb6e798555636d0'
R12_CAPTURE = ROOT / 'artifacts/bomberman-r12-20261215'
R13 = '74bd4610bbf0db8b58e84d3190c8317cea462c7dca6ca38064f288d0fc0a48b6'
R13_CAPTURE = ROOT / 'artifacts/bomberman-r13-20261216'
R14 = '565f90f5fd88e57a306ab9fcd51f16467728aacd700c23e3f7689edb70aa300e'
R14_CAPTURE = ROOT / 'artifacts/bomberman-r14-20261216'
R15 = '8bc0689d9119728b090968c0819cf4af9d2402abd4b2983e7716f9171ef41140'
R15_CAPTURE = ROOT / 'artifacts/bomberman-r15-20261216'
R16 = 'a1d528c3645e53a73298ebecc5aba092603b36ff7620c5006eb815f637e14707'
R16_CAPTURE = ROOT / 'artifacts/bomberman-r16-20261216'
R13_BOMB = '906de777013b9be686f6a7cbd82529b4b250f0ccb74b41aee945d58ba768ffba'
R14_BOMB = 'e30b5fecbfd1f2f587d357f05d36bdb4a3376b8db12b410bf469db74fac3355d'
SMASHES = ('FSMASH', 'USMASH', 'DSMASH')
RECOVERY = ('DASH_ATTACK', 'USP_GROUND', 'USP_AIR')
AERIALS = {'NAIR': (22, 22, 0, 0), 'FAIR': (16, 3, 0, 1), 'BAIR': (27, -15, 0, 0),
           'UAIR': (10, 3, 0, -1), 'DAIR': (22, 24, 0, 0)}
AERIAL_CROUCH = (*AERIALS, 'CROUCH_DOWN', 'CROUCH', 'CROUCH_UP')
# Local contact offset, radius and active ticks for each uninterrupted hit.
REACH_ATTACKS = {
    'JAB1': ((3, 0, 1), 76, 4), 'JAB2': ((3, 0, -1), 76, 4), 'JAB3': ((3, 0, 1), 80, 5),
    'UTILT': ((3, 0, 1), 72, 8), 'DTILT': ((24, 0, 0), 58, 6),
    'FSMASH': ((3, 0, 1), 65, 5), 'USMASH': ((0, 22, 39), 96, 7), 'DSMASH': ((27, 0, 6), 64, 5),
    'NAIR': ((22, 0, 0), 56, 20), 'DAIR': ((24, 0, 0), 65, 16),
}
THROWS = ('GRAB_LOWER_REACH_STUDY_V1', 'GRAB_PULL_LOWER_REACH_STUDY_V1', 'THROW_F_NATIVE_V1', 'THROW_B_NATIVE_V1')
REACH_MOTIONS = (*REACH_ATTACKS, *THROWS)
RESULTS_MOTIONS = ('UAIR', 'VICTORY', 'LOSE')
R10_GAME_INPUTS = {'BombermanSpecial.asm', 'main.asm', 'moves_data.asm', 'bomb.bin', 'bomb_fx_layout.asm'}
LOCOMOTION = set('IDLE WALK DASH RUN BRAKE TURN RUN_TURN JUMP_SQUAT JUMP JUMP_AERIAL FALL LAND'.split())
REGRESSIONS = (
    'tests.test_css_preview_generation', 'tests.test_css_preview_runtime',
    'tests.test_css_particle_heap_runtime', 'tests.test_tagteam_match_pool',
    'tests.test_tagteam_match_pool_runtime', 'tests.test_sram96_generation',
    'tests.test_sram96_runtime', 'tests.test_sram96_capture_metadata',
    'tests.css_native_file_metadata_controls', 'tests.test_ninja_alpha_edge',
)


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')


def inventory(package):
    return {path.relative_to(package).as_posix(): digest(path)
            for path in sorted(package.rglob('*')) if path.is_file()}


def check_source(package, baseline, slots, *, release='r9'):
    before = inventory(baseline)
    after = inventory(package)
    old_clips = {name: sha for name, sha in before.items() if name.startswith('animations/')}
    new_clips = {name: sha for name, sha in after.items() if name.startswith('animations/')}
    if len(old_clips) != 199 or old_clips.keys() != new_clips.keys():
        raise ValueError('The candidate must provide all 199 R8 animation filenames')
    changed = {Path(name).stem for name, sha in new_clips.items() if sha != old_clips[name]}
    if release == 'r14':
        files = {name for name in before.keys() | after.keys() if before.get(name) != after.get(name)}
        previous = read(baseline / 'source-manifest.json')
        manifest = read(package / 'source-manifest.json')
        allowed = {'files', 'bomb', 'whole_bomb_revision'}
        metadata = {key for key in previous.keys() | manifest.keys() if previous.get(key) != manifest.get(key)}
        if (slots or changed or before.keys() != after.keys() or files != {'bomb.bin', 'source-manifest.json'}
                or before['bomb.bin'] != R13_BOMB or after['bomb.bin'] != R14_BOMB or metadata != allowed
                or manifest['files'] != (previous['files'] | {'bomb.bin': R14_BOMB})
                or manifest['whole_bomb_revision'] != dict(parent_manifest_sha256=before['source-manifest.json'],
                                                          parent_bomb_sha256=R13_BOMB)
                or after.get(manifest['active_source_scene']) != manifest['blend_sha256']):
            raise ValueError('R14 requires the matched whole-bomb change and the untouched R13 fighter source')
        return changed, after
    if not changed or (slots is None and changed - LOCOMOTION) or (slots is not None and changed != set(slots)):
        raise ValueError(f'Unexpected changed motions: {sorted(changed)} (requested {slots})')
    if release == 'r17':
        sys.path.insert(0, str(ROOT))
        from scripts.bomberman import bm64_package, presentation
        if (before['source-manifest.json'] != bm64_package.R16_MANIFEST
                or set(after) != set(before) | {presentation.VOICE}
                or bm64_package.guard(package)['files'] != after or changed != set(RESULTS_MOTIONS)
                or any((package/name).read_bytes() != raw for name, raw in presentation.bindings(baseline).items())):
            raise ValueError('R17 requires the matched results, bomb, audio and uppercut package')
    for name in before.keys() | after.keys():
        if before.get(name) == after.get(name) or name in new_clips:
            continue
        # Models, game scripts, attributes, audio and dependencies are frozen.
        if not (name.endswith(('.blend', '.json')) or re.search(r'\.blend\d+$', name)
                or release == 'r10' and name in R10_GAME_INPUTS
                or release == 'r11' and name == 'main.asm'
                or release == 'r12' and name in ('main.asm', 'moves_data.asm', 'bomb.bin')
                or release == 'r13' and name in ('main.asm', 'moves_data.asm', 'character.bin')
                or release == 'r17' and name in presentation.FILES
                or release in ('r15', 'r16') and name == 'moves_data.asm'):
            raise ValueError('Non-motion game input changed: ' + name)
    if release == 'r16':
        def unchanged_actions(folder):
            source = (folder / 'moves_data.asm').read_text()
            for slot in REACH_ATTACKS:
                source, count = re.subn(r'(?ms)^' + slot + r':.*?(?=^\w+:)', '', source)
                if count != 1:
                    raise ValueError('Missing or duplicate attack command: ' + slot)
            return source
        manifest = read(package / 'source-manifest.json')
        if (changed != set(REACH_MOTIONS) or before.keys() != after.keys()
                or manifest.get('reach_revision') != dict(parent_manifest_sha256=before['source-manifest.json'],
                                                           clips=list(REACH_MOTIONS))
                or manifest['files']['moves_data.asm'] != after['moves_data.asm']
                or unchanged_actions(package) != unchanged_actions(baseline)):
            raise ValueError('Expected only the R16 reach and grab motions and their reviewed commands')
    if release == 'r15':
        old_moves = (baseline / 'moves_data.asm').read_text()
        new_moves = (package / 'moves_data.asm').read_text()
        for slot, (bone, x, y, z) in AERIALS.items():
            def hit_fields(source):
                body = re.search(r'(?ms)^' + slot + r':(.*?)(?=^\w+:)', source)
                hits = re.findall(r'Moveset\.HITBOX\(([^)]*)\)', body.group(1)) if body else []
                if len(hits) != 1:
                    raise ValueError(f'Expected one authored aerial contact in {slot}')
                return [int(value, 0) for value in hits[0].split(',')]
            expected = hit_fields(old_moves)
            expected[0] = bone
            expected[3:6] = [x,y,z]
            expected[-2:] = [0 if slot in ('FAIR','UAIR') else 1, 1]
            if hit_fields(new_moves) != expected:
                raise ValueError(f'{slot} requires its reviewed native limb, contact and on-hit SFX')
        def retained(source):
            for slot in AERIALS:
                source, count = re.subn(r'(?ms)^' + slot + r':.*?(?=^\w+:)', '', source)
                if count != 1:
                    raise ValueError(f'Missing or duplicate {slot} move')
            return source
        if changed != set(AERIAL_CROUCH) or retained(old_moves) != retained(new_moves):
            raise ValueError('R15 requires eight changed motions and isolated aerial commands')
    if release == 'r11':
        old = (baseline / 'main.asm').read_text()
        row = 'Action.TurnRun,File.BOMBERMAN_ANIM_RUN_TURN,BombermanMoves.run_turn,0x1)'
        if (changed != {'RUN_TURN'} or old.count(row) != 1 or
                (package / 'main.asm').read_text() != old.replace(row, row.replace('0x1)', '0x40000001)'))):
            raise ValueError('R11 requires only the effective TurnRun carrier flag and corresponding animation')
    if release == 'r12':
        def scripts_without_smashes(directory):
            source = (directory / 'moves_data.asm').read_text()
            for slot in SMASHES:
                source, count = re.subn(r'(?ms)^' + slot + r':.*?(?=^\w+:)', '', source)
                if count != 1:
                    raise ValueError('Missing or duplicate smash moveset: ' + slot)
            return source
        old = (baseline / 'main.asm').read_text()
        expected, count = re.subn(r'(Action\.FSmash\w*,File\.BOMBERMAN_ANIM_FSMASH,BombermanMoves\.FSMASH,)0x1\)', r'\g<1>0x40000001)', old)
        if (changed != set(SMASHES) or count != 5 or (package / 'main.asm').read_text() != expected
                or scripts_without_smashes(package) != scripts_without_smashes(baseline)):
            raise ValueError('R12 requires isolated smash changes and five forward-smash carrier bindings')
    if release == 'r13':
        old = (baseline / 'main.asm').read_text()
        row = 'Action.FallSpecial,File.BOMBERMAN_ANIM_FALL_SPECIAL,BombermanMoves.quiet,0x1)'
        if (changed != set(RECOVERY) or old.count(row) != 1 or
                (package / 'main.asm').read_text() != old.replace(row, row.replace('_ANIM_FALL_SPECIAL', '_ANIM_FALL'))):
            raise ValueError('R13 requires the three original status motions and shared ordinary fall')
        old_moves = (baseline/'moves_data.asm').read_text()
        before = 'Moveset.HITBOX(22,0,0,0,0,0,35,1,1,9,0,0,1,30,0,85,45,1,1)'
        after_hit = before.replace('22,0,0,0,0,0,35', '22,0,0,20,0,-8,40')
        if old_moves.count(before) != 1 or (package/'moves_data.asm').read_text() != old_moves.replace(before, after_hit):
            raise ValueError('R13 unexpectedly altered another attack or moveset event')
        if after['character.bin'] != '34da21fcfa311c36c73da29fd3299f97a358712ab3ffb332e3b2b64d54627afd':
            raise ValueError('R13 needs the reviewed jetpack body variants')
    manifest = read(package / 'source-manifest.json')
    if after.get(manifest['active_source_scene']) != manifest['blend_sha256']:
        raise ValueError('Active scene differs from the matched candidate manifest')
    owned = read(package / 'animation_sources.json')['owned']
    for slot in changed:
        if after[f'animations/{slot}.bin'] != owned[slot]['sha256']:
            raise ValueError('Candidate motion differs from its source binding: ' + slot)
    return changed, after


def stage_workspace(source, workspace, package):
    ignore = shutil.ignore_patterns('.git', '__pycache__', '*.pyc')
    workspace.mkdir()
    for directory in ('extra_graphics', 'extra_imports', 'extra_music', 'extra_resources',
                      'extra_stages', 'extra_toggles', 'scripts', 'smashremix', 'smashremix_extra',
                      'smashremix_overwrite', 'src', 'templates', 'tests'):
        shutil.copytree(source / directory, workspace / directory, ignore=ignore)
    (workspace / 'extra_characters').mkdir()
    for fighter in (source / 'extra_characters').iterdir():
        target = workspace / 'extra_characters' / fighter.name
        if fighter.is_dir():
            shutil.copytree(package if fighter.name == 'Bomberman' else fighter, target, ignore=ignore)
        elif fighter.is_file():
            shutil.copy2(fighter, target)
    for filename in ('character_appender.py', 'SSB.py', 'patch_extra.bat', 'version.txt',
                     'ini.txt', 'rdb.txt', 'main.asm', '.gitattributes', '.gitmodules'):
        shutil.copy2(source / filename, workspace / filename)


def run(workspace, out, label, argv, env=None):
    print(f'{time.strftime("%H:%M:%S")} {label}', flush=True)
    log = out / (label + '.log')
    with log.open('xb') as stream:
        result = subprocess.run(argv, cwd=workspace, env=env, stdout=stream, stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError(f'{label} exited {result.returncode}, see {log}')


def check_descriptors(old_image, image, old_labels, labels, aliases, changed, release):
    """Read native status indices and compare each fighter/menu row including its moving script label."""
    fighter = labels['Character.BOMBERMAN_character_struct']
    old_fighter = old_labels['Character.BOMBERMAN_character_struct']
    status_indices = {status: image.word(0x80128DD8 + 20 * status) >> 22 for status in range(0xDC)}
    for status, index in status_indices.items():
        if old_image.word(0x80128DD8 + 20 * status) >> 22 != index:
            raise ValueError(f'Common status {status:#x} changed motion index')
    if release in ('r13', 'r15', 'r16', 'r17'):
        private = labels['Character.BOMBERMAN_action_array']
        old_private = old_labels['Character.BOMBERMAN_action_array']
        count = (image.word(fighter + 0x68) - private) // 20
        if count != (old_image.word(old_fighter + 0x68) - old_private) // 20:
            raise ValueError('Private status count differs')
        for i in range(count):
            word = image.word(private + 20*i)
            if word != old_image.word(old_private + 20*i):
                raise ValueError('Private status flags or motion index changed')
            status_indices[0xDC+i] = word >> 22
    old_names = {}
    for name, value in old_labels.items():
        if value >= 0x80400000:
            old_names.setdefault(value, []).append(name)
    routes = {slot: [] for slot in changed}
    by_file = {aliases[slot]: slot for slot in changed}
    replacements = {}
    if release in ('r10', 'r11', 'r12', 'r13'):
        dance = (aliases['TAUNT'], labels['Bomberman.BombermanMoves.stage_clear'], 1)
        landing = (aliases['LAND'], labels['Bomberman.BombermanMoves.quiet'], 1)
        replacements = {('action', status_indices[0xBD]): dance, ('menu', 4): dance, ('menu', 7): dance,
                        ('action', status_indices[0xD6]): landing, ('action', status_indices[0xDA]): landing}
    if release in ('r11', 'r12', 'r13'):
        replacements['action', status_indices[0x13]] = (
            aliases['RUN_TURN'], labels['Bomberman.BombermanMoves.run_turn'], 0x40000001)
    if release in ('r12', 'r13'):
        for status in range(0xCA, 0xD1):
            slot = 'FSMASH' if status < 0xCF else ('USMASH' if status == 0xCF else 'DSMASH')
            replacements['action', status_indices[status]] = (
                aliases[slot], labels['Bomberman.BombermanMoves.' + slot], 0x40000001 if slot == 'FSMASH' else 1)
    if release == 'r13':
        replacements['action', status_indices[0x3A]] = (aliases['FALL'], labels['Bomberman.BombermanMoves.quiet'], 1)
    if release == 'r17':
        from scripts.bomberman.presentation import MENU
        for index, (slot, command) in MENU.items():
            replacements['menu', index] = aliases[slot], labels['Bomberman.BombermanMoves.'+command], 1
    shifted = []
    for name, pointer in [('action', 0x64), ('menu', 0x68)]:
        def rows(rom, actor):
            count = rom.word(actor + 0x6C) if name == 'action' else rom.word(rom.word(actor + 0x70))
            if not 0 < count <= 512:
                raise ValueError('Invalid Bomberman descriptor count')
            return list(struct.iter_unpack('>III', rom.block(rom.word(actor + pointer), count * 12)))
        prior, current = rows(old_image, old_fighter), rows(image, fighter)
        for i, (old, new) in enumerate(zip(prior, current, strict=True)):
            fid, address, flags = old
            target = replacements.get((name, i))
            if target is not None:
                if new != target:
                    raise ValueError(f'Incorrect {release.upper()} {name} row {i}: {new}')
            else:
                # Runtime code size may move addresses. Require the same exact script
                # symbol at the new address. Original Main-relative words must stay exact.
                symbols_at_old = old_names.get(address, [])
                same_script = (any(labels.get(key) == new[1] for key in symbols_at_old)
                               if symbols_at_old else new[1] == address)
                if new[0] != fid or new[2] != flags or not same_script:
                    raise ValueError(f'Unexpected {name} descriptor change at {i}: {old} -> {new}')
                if address != new[1]:
                    shifted.append([name, i, next(key for key in symbols_at_old if labels.get(key) == new[1])])
            if new[0] in by_file:
                slot = by_file[new[0]]
                if name == 'menu':
                    routes[slot].append([name, i])
                else:
                    routes[slot].extend([name, status] for status, index in status_indices.items() if i == index)
    if any(not uses for uses in routes.values()):
        raise ValueError('A changed motion has no compiled common action or menu binding')
    return routes, shifted


def compare_files(old_rom, rom, symbols, file_asm, package, changed, *, release='r9'):
    from tests.blitz_mips import symbols as parse_symbols
    from tests.css_native_files import compiled_file_table, compiled_fighter_count
    from tests.test_css_preview_runtime import CssRom

    image = CssRom(rom)
    old_image = CssRom(old_rom)
    old_files = compiled_file_table(old_image)
    files = compiled_file_table(image)
    labels = parse_symbols(symbols)
    if len(files) != 8351 or len(files) != len(old_files) or compiled_fighter_count(labels) != 126:
        raise ValueError('R8 native file or fighter inventory differs')
    aliases = {slot: int(native, 16) for slot, native in re.findall(
        r'^\s*constant BOMBERMAN_ANIM_(\w+)\(0x([\dA-Fa-f]+)\)', file_asm.read_text(), re.M)}
    if len(aliases) != 199 or len(set(aliases.values())) != 199:
        raise ValueError('Bomberman motion aliases differ from the 199-file package')
    for slot, native in aliases.items():
        if files[native].extract('data') != (package / 'animations' / (slot + '.bin')).read_bytes():
            raise ValueError('Compiled motion does not match its source: ' + slot)
    fighter = labels['Character.BOMBERMAN_character_struct']
    old_labels = parse_symbols(old_rom.parent / 'symbols.log')
    actual = set()
    changed_ids = {aliases[slot] for slot in changed}
    permitted = changed_ids.copy()
    bomb_id = image.word(fighter + 0x14)
    if release in ('r10', 'r11', 'r12', 'r13', 'r15', 'r16', 'r17'):
        if files[bomb_id].extract('data') != (package / 'bomb.bin').read_bytes():
            raise ValueError('Compiled bomb differs from the matched package')
        if release == 'r10' and files[bomb_id].data != old_files[bomb_id].data:
            permitted.add(bomb_id)
        if release in ('r12', 'r17'):
            permitted.add(bomb_id)
        if release == 'r13':
            permitted.add(image.word(fighter + 12))
    for index, (a, b) in enumerate(zip(old_files, files)):
        if (a.idx, a.res) != (b.idx, b.res) or (a.tbl != b.tbl and index not in changed_ids):
            raise ValueError(f'Native relocation metadata changed for File {index}')
        if index in changed_ids:
            # The appender locates the first nonzero node pointer in each new Figatree.
            first_node = next((offset for offset in range(0, len(b.data), 4)
                               if any(b.data[offset:offset + 4])), None)
            if first_node is None or b.tbl != first_node:
                raise ValueError(f'Compiled motion relocation head differs for File {index}')
        if a.data != b.data:
            actual.add(index)
    if release == 'r17':
        from scripts.bomberman.runtime.verify_sound_shift import verify
        sound_moves = verify(old_image, image, old_rom.parent.parent/'workspace', rom.parent.parent/'workspace',
                             labels, old_files, files, actual-permitted)
        permitted.update(image.word(labels[f'Character.{key}_character_struct']) for key in sound_moves)
    if actual != permitted:
        raise ValueError(f'Unexpected stored native File differences: {sorted(actual)}')
    routes, shifted = check_descriptors(old_image, image, old_labels, labels, aliases, changed, release)
    # The motion descriptor array starts at action 6. The menu array starts at zero.
    bindings = {}
    for name, pointer, index in [('Fall', 0x64, 0x1A - 6), ('FallAerial', 0x64, 0x1B - 6),
                                 ('menu 9', 0x68, 9)]:
        row = image.word(fighter + pointer) + 12 * index
        native, flags = image.word(row), image.word(row + 8)
        if native != aliases['FALL'] or flags != 1:
            raise ValueError('Compiled FALL binding differs: ' + name)
        bindings[name] = {'File': native, 'flags': flags}
    result = dict(native_File_count=len(files), unchanged_native_Files=len(files) - len(actual),
                  changed_motions={slot: aliases[slot] for slot in sorted(changed)},
                  FALL_bindings=bindings, movement_bindings=routes, fighter_id=hex(image.fighter_id(fighter)))
    if release in ('r10', 'r11', 'r12', 'r13', 'r15', 'r16', 'r17'):
        from scripts.bomberman.runtime import verify_air_landing_timing
        css = labels['CharacterSelect.selection_action_table'] + 4 * image.fighter_id(fighter)
        if image.word(css) != 0x00010004:
            raise ValueError('Bomberman selection does not select menu submotion 4')
        stage_clear = labels['Bomberman.BombermanMoves.stage_clear']
        words = struct.unpack('>7I', image.block(stage_clear, 28))
        if words != (0x18000000, 0xAC000000, 0x04000006, 0xAC000009, 0x0400005B, 0xAC000000, 0):
            raise ValueError('Stage-clear expression schedule differs from the reviewed dance')
        sys.path.insert(0, str(ROOT / 'scripts/ssb64_model'))
        import figatree
        import model_files
        model = model_files.load(package / 'main.bin', package / 'character.bin', 0x420, 0, 8, {})
        dance = figatree.load(model, bytes(files[aliases['TAUNT']].extract('data')), flags=1)
        if dance['frames'] != 113 or dance['loop'] or dance['note']:
            raise ValueError('Stage-clear dance must finish after 112 ticks')
        result.update(changed_native_Files=sorted(actual), bomb_File=bomb_id,
                      stage_clear=dict(ticks=112, expression_events=[[0, 0], [6, 9], [97, 0]],
                                       status='0xBD', menu_slots=[4, 7], CSS_selector=hex(image.word(css))),
                      shifted_script_labels=shifted)
        old_version = {'r10': 'R9', 'r11': 'R10', 'r12': 'R11', 'r13': 'R12', 'r15': 'R14',
                       'r16': 'R15', 'r17': 'R16'}[release]
        result['landing_timing'] = {
            old_version: verify_air_landing_timing.verify(old_rom, old_labels, aliases,
                         old_rom.parent.parent / 'workspace/extra_characters/Bomberman', old=old_version == 'R9'),
            release.upper(): verify_air_landing_timing.verify(rom, labels, aliases, package),
        }
        if release == 'r17':
            from scripts.bomberman.runtime import attack_reach
            from scripts.bomberman.bm64_results import UP_HIT
            result['stage_clear']['menu_slots'] = [2, 4, 7]
            result['verified_sound_relocations'] = sound_moves
            result['attack_reach'] = attack_reach.compare((old_image, old_labels, old_files),
                    (image, labels, files), aliases, routes, {'UAIR': UP_HIT}, ('R16', 'R17'))
        if release == 'r16':
            from scripts.bomberman.runtime import attack_reach
            for slot, status, ticks in zip(THROWS, (0xA6, 0xA7, 0xA9, 0xAA), (28, 12, 36, 40)):
                index = image.word(0x80128DD8 + 20*status) >> 22
                flags = image.word(image.word(fighter + 0x64) + 12*index + 8)
                packed = bytes(files[aliases[slot]].extract('data'))
                clip = figatree.load(model, packed, flags=flags)
                if (['action', status] not in routes[slot] or flags != 0x10000001 or clip['note']
                        or clip['loop'] or clip['frames'] != ticks+1):
                    raise ValueError(f'Incorrect native grab motion descriptor or length for {slot}')
            result['attack_reach'] = attack_reach.compare(
                (old_image, old_labels, old_files), (image, labels, files), aliases, routes, REACH_ATTACKS)
        if release == 'r15':
            commands = {}
            for slot, following in zip(AERIALS, (*list(AERIALS)[1:], 'stage_clear')):
                def command_bytes(source, names):
                    key = 'Bomberman.BombermanMoves.'
                    start, end = names[key + slot], names[key + following]
                    return source.block(start, end-start)
                original = bytearray(command_bytes(old_image, old_labels))
                native = command_bytes(image, labels)
                # Make Attack is five words. All surrounding commands, target and combat
                # fields must remain byte-identical, including landing flags and timing.
                indices = [i for i in range(0, len(original), 4) if original[i] >> 2 == 3]
                if len(indices) != 1:
                    raise ValueError(f'Expected one Make Attack in {slot}')
                at = indices[0]
                bone, x, y, z = AERIALS[slot]
                first = struct.unpack_from('>I', original, at)[0]
                struct.pack_into('>I', original, at, (first & ~(0xff << 13)) | (bone << 13))
                struct.pack_into('>hhh', original, at+6, x, y, z)
                sfx = struct.unpack_from('>H', original, at+16)[0]
                if (sfx & 0x7F) != 0x22:
                    raise ValueError(f'{slot} has an unexpected historical on-hit sound')
                if slot in ('FAIR', 'UAIR'):
                    struct.pack_into('>H', original, at+16, sfx & ~2)
                if bytes(original) != native:
                    raise ValueError(f'{slot} combat values, size, landing flag, schedule or offset differ')
                commands[slot] = dict(joint=bone, offset=[x,y,z], radius=35, on_hit_sfx_level=1,
                                      on_hit_sfx_type=0 if slot in ('FAIR','UAIR') else 1,
                                      unchanged_damage_knockback_and_timing=True)
            result['aerial_commands'] = commands
        if release == 'r11':
            native = aliases['RUN_TURN']
            prior = figatree.load(model, bytes(old_files[native].extract('data')), flags=1)
            fixed = figatree.load(model, bytes(files[native].extract('data')), flags=0x40000001)
            if (prior['note'] or fixed['note'] or fixed['names'] != ['TransN', *prior['names']]
                    or prior['frames'] != fixed['frames'] or prior['loop'] != fixed['loop']
                    or {node: tracks for node, tracks in fixed['values'].items() if node != 'TransN'} != prior['values']):
                raise ValueError('TurnRun carrier update changed the existing body animation')
            displacement = fixed['values']['TransN']['tz']
            pointer = labels['Bomberman.BombermanMoves.run_turn']
            words = struct.unpack('>4I', image.block(pointer, 16))
            if (words != (0x0400000C, 0x58000001, 0x5C000001, 0) or len(displacement) != 19
                    or (displacement[0], displacement[-1]) != (0., 0.)
                    or max(displacement) != 198. or displacement.index(198.) != 12):
                raise ValueError('TurnRun carrier displacement and compiled pivot event must peak together on tick 12')
            result['turn_run'] = dict(status=0x13, File=native, flags=0x40000001,
                                      frames=fixed['frames'], carrier='TransN', pivot_event_tick=12,
                                      translation_z_range=[min(displacement), max(displacement)],
                                      R10_visible_tracks_exact=True)
        if release == 'r12':
            for slot, following in zip(SMASHES, ('USMASH', 'DSMASH', 'NAIR')):
                def combat_commands(source, names):
                    prefix = 'Bomberman.BombermanMoves.'
                    start, end = names[prefix + slot], names[prefix + following]
                    words = list(struct.unpack(f'>{(end-start)//4}I', source.block(start, end-start)))
                    commands, eyes, cursor = [], [], 0
                    while cursor < len(words):
                        word = words[cursor]
                        if word >> 26 == 3:  # The five-word Make Attack event.
                            # Keep collision group, damage, element, knockback, angle,
                            # SFX, air/ground targets. Only the bone, offset and size vary.
                            commands.append([word & ~(0xFF << 13), words[cursor+3], words[cursor+4]])
                            cursor += 5
                        elif word >> 24 == 0xAC:
                            eyes.append(word & 0xFFFFFF)
                            cursor += 1
                        else:
                            commands.append(word)
                            cursor += 1
                    return commands, eyes
                previous, _ = combat_commands(old_image, old_labels)
                current, eyes = combat_commands(image, labels)
                if previous != current or eyes != [10, 0]:
                    raise ValueError(f'{slot} altered the attack schedule or combat properties')
    return result


def stage_native_capture(workspace, candidate, target):
    """Prepare the actual File inputs consumed by the native item actor and draw probe."""
    inputs = target / 'inputs'
    inputs.mkdir(parents=True)
    (target / 'qualification-v1').mkdir()
    for name in ('build.json', 'ssb64asm_extra.z64', 'symbols.log', 'File.asm'):
        shutil.copy2(candidate / name, target / name)
    shutil.copy2(candidate / 'motion-heap.json', target / 'qualification-v1/motion-heap.json')
    for name in ('main.bin', 'main_reqlist.txt', 'character.bin', 'config.yaml', 'bomb.bin',
                 'sprites.bin', 'source-manifest.json'):
        shutil.copy2(workspace / 'extra_characters/Bomberman' / name, inputs / name)
    run(workspace, target, 'dependency-graph', [sys.executable, '-B', 'scripts/bomberman/audit_full29_aux_v1.py',
        '--capture', target, '--output', target / 'owned-aux-graph-v1.json'])


def capture_checkpoint(candidate, callback_script):
    """Tie a retriable paired-actor run to its original ROM, capture and completed checks."""
    receipts = ('build.json', 'source-inputs.json', 'native-File-delta.json', 'boot.json',
                'motion-heap.json', 'bomberman-callbacks.json', 'translation-guard.json')
    return dict(receipts={name: digest(candidate / name) for name in receipts},
                callback_checker=digest(callback_script), capture=inventory(candidate / 'native-capture'))


def check_reversals(workspace, candidate, old_capture, capture, historical, release):
    probe = ROOT / 'scripts/bomberman/probe_native_run_stop_v1.py'
    cases = {}
    for label, source, expected in [('R10', old_capture, 'reported-fault'), (release.upper(), capture, 'turned-both-ways')]:
        out = candidate / (label + '-reversal')
        if label == 'R10' and historical:
            out.mkdir()
            shutil.copy2(historical, out / 'actor.json')
        else:
            argv = [sys.executable, '-B', probe, '--capture', source, '--direct-reversal', 'right', '--output', out]
            if label == 'R10':
                argv.append('--expect-reported-fault')
            run(workspace, candidate, label + '-reversal', argv)
        actor = read(out / 'actor.json')
        build = read(source / 'build.json')
        trace = actor['direct_reversal']
        if (not actor['passed'] or not actor['no_fabricated_FP'] or not actor['no_live_RAM_seed']
                or actor['rom_sha256'] != build['rom_sha256'] or actor['symbols_sha256'] != build['symbols_sha256']
                or trace['outcome'] != expected or trace['initial_direction'] != 'right'
                or trace['carrier_audit']['scanned_statuses'] != 231):
            raise ValueError(f'{label} native directional reversal evidence differs from its capture')
        if label == 'R10':
            load = trace['ground_x_loads'][-1]
            if (trace['fault_pc'], trace['fault_address'], load['status'], load['carrier'],
                    load['stick'], load['tick']) != (0x800D8C58, 0x1C, 0x13, 0, -80, 15):
                raise ValueError('Historical control did not reproduce the reported null-carrier access')
        cases[label] = dict(outcome=expected, ROM_SHA256=actor['rom_sha256'], receipt_SHA256=digest(out / 'actor.json'))
    return cases


def inherited_r13_checks(old):
    previous = read(old / 'qualification.json')
    identity = read(old / 'build.json')
    if (not previous['passed'] or previous['ROM_SHA256'] != identity['rom_sha256'] or identity['rom_sha256'] != R13
            or previous['baseline_ROM_SHA256'] != R12 or previous['symbols_SHA256'] != identity['symbols_sha256']
            or previous['stability_checks'] != 79 or set(previous['smash_reach']) != set(SMASHES)
            or not re.search(r'^Ran 79 tests in .*\n\s*OK$', (old / 'regressions.log').read_text(errors='replace'), re.M)):
        raise ValueError('R14 requires the completed R13 release and its 79 passing general tests')
    names = ('R13-reversal/actor.json', 'R13-smashes/actor.json', 'R13-dash-recovery/actor.json')
    for name in names:
        actor = read(old / name)
        if not actor['passed'] or any(actor[key] != identity[key] for key in ('rom_sha256', 'symbols_sha256')):
            raise ValueError(f'Unmatched R13 fighter actor receipt: {name}')
    jet = read(old / 'jetpack/jet.json')
    if (not jet['passed'] or jet['candidate']['rom_sha256'] != R13 or
            previous['jetpack_receipt_SHA256'] != digest(old / 'jetpack/jet.json') or
            previous['dash_and_recovery_receipt_SHA256'] != digest(old / names[2]) or
            previous['direct_reversal']['R13']['receipt_SHA256'] != digest(old / names[0]) or
            previous['smash_reach'] != read(old / names[1])['comparison']):
        raise ValueError('R13 published fighter evidence disagrees with the individual native receipts')
    return dict(executed_for='R13', ROM_SHA256=R13, retested_on_R14=False,
                general_stability_checks=79, equivalence_proof='native-File-delta.json',
                receipts={name: digest(old / name) for name in (*names, 'jetpack/jet.json',
                          'qualification.json', 'regressions.log', 'native-File-delta.json')})


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--package', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--release', choices=('r9', 'r10', 'r11', 'r12', 'r13', 'r14', 'r15', 'r16', 'r17'), default='r9')
    parser.add_argument('--baseline', type=Path, help='Predecessor capture containing workspace/ and candidate/')
    parser.add_argument('--callback-check', type=Path, help='Compiled bomb callback suite')
    parser.add_argument('--baseline-reversal', type=Path, help='Qualified R10 historical direct-reversal actor.json')
    parser.add_argument('--baseline-smashes', type=Path, help='Measured R11 native smash actor.json')
    parser.add_argument('--baseline-dash', type=Path, help='Measured R11 native Run+A and post-Jet actor.json')
    parser.add_argument('--baseline-aerials', type=Path, help='Measured R14 native crouch and five aerials actor.json')
    parser.add_argument('--baseline-throws', type=Path, help='Paired R15 controller evidence for both throws')
    parser.add_argument('--resume-built', action='store_true',
                        help='Resume from verified assembly or retry an incomplete R16 paired-actor check.')
    parser.add_argument('--slots', nargs='+', help='Exact set of motion names expected to change')
    args = parser.parse_args()
    release = args.release
    followup = release != 'r9'
    base = (args.baseline or {'r9': BASELINE, 'r10': R9_CAPTURE, 'r11': R10_CAPTURE,
                              'r12': R11_CAPTURE, 'r13': R12_CAPTURE, 'r14': R13_CAPTURE, 'r15': R14_CAPTURE,
                              'r16': R15_CAPTURE, 'r17': R16_CAPTURE}[release]).resolve()
    source, out = args.package.resolve(), args.output.resolve()
    if os.getenv('BLITZ_HEAVY_LOCK_HELD') != '1':
        raise ValueError('Run through scripts/heavy_resource.py')
    if out.exists() != args.resume_built or not out.is_relative_to(ROOT / 'artifacts') or any(
            out.is_relative_to(path) for path in (source, base)):
        raise ValueError('Select a fresh artifacts directory outside the package and R8 capture')
    old, frozen = base / 'candidate', base / 'workspace'
    old_rom = old / ('ssb64asm_extra.z64' if followup else 'EXTRA29-BOMBERMAN-R8-SRAM96.z64')
    if release == 'r17':
        previous = read(old / 'qualification.json')
        if (not previous['passed'] or previous['ROM_SHA256'] != R16 or previous['baseline_ROM_SHA256'] != R15
                or digest(old / previous['paired_throws']) != previous['paired_throws_receipt_SHA256']
                or previous['symbols_SHA256'] != digest(old / 'symbols.log') or previous['stability_checks'] != 79):
            raise ValueError('R17 requires the qualified R16 roster and paired throws')
        expected_sha = R16
    elif release == 'r16':
        previous = read(old / 'qualification.json')
        if (not previous['passed'] or previous['ROM_SHA256'] != R15 or previous['baseline_ROM_SHA256'] != R14
                or previous['aerial_crouch_receipt_SHA256'] != digest(old / 'R15-aerial-crouch/actor.json')
                or previous['symbols_SHA256'] != digest(old / 'symbols.log') or previous['stability_checks'] != 79):
            raise ValueError('R16 requires the qualified R15 roster and aerial control')
        expected_sha = R15
    elif release == 'r15':
        previous = read(old / 'qualification.json')
        if (not previous['passed'] or previous['ROM_SHA256'] != R14 or previous['baseline_ROM_SHA256'] != R13
                or previous['tilt_receipt_SHA256'] != digest(old / 'tilt/tilt.json')
                or previous['bomb_floor_receipt_SHA256'] != digest(old / 'bomb-floor/floor.json')):
            raise ValueError('R15 requires the fully qualified R14 bomb and roster')
        expected_sha = R14
    elif release == 'r14':
        inherited = inherited_r13_checks(old)
        expected_sha = R13
    elif release == 'r13':
        previous = read(R12_CAPTURE / 'candidate/qualification.json')
        if (not previous['passed'] or previous['ROM_SHA256'] != R12 or previous['baseline_ROM_SHA256'] != R11
                or set(previous['smash_reach']) != set(SMASHES)):
            raise ValueError('R13 requires a qualified R12 with all three verified smashes')
        expected_sha = R12
    else:
        expected_sha = {'r9': R8, 'r10': R9, 'r11': R10, 'r12': R11}[release]
    if digest(old_rom) != expected_sha or read(old / 'qualification.json')['ROM_SHA256'] != expected_sha:
        raise ValueError('Qualified predecessor ROM required')
    if followup and (digest(old / 'source-inputs.json') != read(old / 'qualification.json')['source_inventory_SHA256']
                     or inventory(frozen / 'extra_characters/Bomberman') != read(old / 'source-inputs.json')):
        raise ValueError('Frozen fighter package differs from the qualified inventory')
    release_files = BASELINE / 'candidate' if followup else old
    changed, source_inventory = check_source(source, frozen / 'extra_characters/Bomberman',
                    args.slots or {'r9': None, 'r10': ['TAUNT'], 'r11': ['RUN_TURN'],
                                   'r12': SMASHES, 'r13': RECOVERY, 'r14': (), 'r15': AERIAL_CROUCH,
                                   'r16': REACH_MOTIONS, 'r17': RESULTS_MOTIONS}[release], release=release)
    workspace, candidate = out / 'workspace', out / 'candidate'
    checkpoint = candidate / 'verified-capture.json'
    retry_throws = args.resume_built and release in ('r16', 'r17') and checkpoint.is_file()
    if args.resume_built:
        if (read(candidate / 'source-inputs.json') != source_inventory or (candidate / 'qualification.json').exists()
                or (candidate / 'native-File-delta.json').exists() and not retry_throws):
            raise ValueError('Resume requires the original matched source and a verified interruption point')
    else:
        candidate.mkdir(parents=True)
        write(candidate / 'source-inputs.json', source_inventory)
        print('Copying frozen predecessor build inputs', flush=True)
        stage_workspace(frozen, workspace, source)
    staged = workspace / 'extra_characters/Bomberman'
    if inventory(staged) != source_inventory:
        raise ValueError('Candidate package changed during staging')
    for name, sha in read(release_files / 'package-before.json').items():
        if not name.startswith('extra_characters/Bomberman/') and digest(workspace / name) != sha:
            raise ValueError('Isolated roster input differs from R8: ' + name)
    def check_input_delay():
        if (workspace / 'src/InputDelay.asm').read_bytes() != (workspace / 'smashremix/src/InputDelay.asm').read_bytes():
            raise ValueError('Canonical InputDelay required')
    check_input_delay()
    if not args.resume_built:
        run(workspace, candidate, 'append', [sys.executable, '-B', '-u', 'character_appender.py', '--sram-profile', 'banked96'])
        run(workspace, candidate, 'assemble', [os.environ['COMSPEC'], '/d', '/c', 'call patch_extra.bat'])
    check_input_delay()
    rom, symbols = candidate / 'ssb64asm_extra.z64', candidate / 'symbols.log'
    for filename, target in [('ssb64asm_extra.z64', rom), ('logfile.log', symbols),
                             ('output.log', candidate / 'output.log'), ('src/File.asm', candidate / 'File.asm'),
                             ('build/sram-layout.json', candidate / 'sram-layout.json')]:
        if args.resume_built:
            if digest(workspace / filename) != digest(target):
                raise ValueError('Stored assembly differs from the isolated workspace: ' + filename)
        else:
            shutil.copy2(workspace / filename, target)
    log = (candidate / 'output.log').read_text(errors='replace')
    ids = dict(re.findall(r'^([A-Z0-9_]+) ID: (0x[0-9A-Fa-f]+)', log, re.M))
    for name, kind in read(release_files / 'build-receipt.json')['packages'].items():
        if ids.get(name.upper()) != kind or f'Added Character: {name.upper()}' not in log:
            raise ValueError('Fresh fighter registration differs: ' + name)
    identity = {'rom_sha256': digest(rom), 'symbols_sha256': digest(symbols)}
    if args.resume_built:
        if read(candidate / 'build.json') != identity:
            raise ValueError('Assembled ROM/symbol hash changed before resuming')
    else:
        write(candidate / 'build.json', identity)
    sys.path[:0] = [str(workspace), str(workspace / 'tests'), str(ROOT)]
    if release == 'r14':
        from scripts.bomberman.runtime.prop_rom_equivalence import compare
        delta = compare(old_rom, rom, symbols, staged, R13_BOMB, R14_BOMB)
    else:
        delta = compare_files(old_rom, rom, symbols, candidate / 'File.asm', staged, changed, release=release)
    if int(delta['fighter_id'], 16) != int(ids['BOMBERMAN'], 16):
        raise ValueError('Registered and compiled Bomberman IDs disagree')
    if retry_throws:
        if delta != read(candidate / 'native-File-delta.json'):
            raise ValueError('Native files or measured reach changed between attempts')
    else:
        write(candidate / 'native-File-delta.json', delta)
    spec = importlib.util.spec_from_file_location('full_roster_boot_check', release_files / 'full_roster_boot_check.py')
    boot_check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(boot_check)
    boot_check.ROOT = workspace
    boot = boot_check.audit(rom, symbols)
    if not boot['offline_boot_checks_passed'] or boot['rom_sha256'] != identity['rom_sha256']:
        raise ValueError('Offline boot evidence differs from the assembled ROM')
    if not retry_throws:
        write(candidate / 'boot.json', boot)
        boot_check.write_profile(boot, candidate)
    env = os.environ.copy()
    for prefix in ('CSS', 'TAGTEAM', 'SRAM96'):
        env[prefix + '_TEST_ROM'] = str(rom)
        env[prefix + '_TEST_SYMBOLS'] = str(symbols)
    runtime = workspace / 'scripts/bomberman/runtime'
    callback_script = runtime / 'check_playtest_feedback_v1.py'
    if followup:
        callback_script = (args.callback_check or ROOT / 'scripts/bomberman/runtime/check_playtest_feedback_v1.py').resolve()
    if retry_throws:
        if capture_checkpoint(candidate, callback_script) != read(checkpoint):
            raise ValueError('R16 native capture, callback checker or completed receipts changed before retry')
    else:
        for label, script in [('motion-heap', runtime / 'verify_playtest_heap_v1.py'),
                              ('bomberman-callbacks', callback_script),
                              ('translation-guard', runtime / 'check_translation_guard_v1.py')]:
            run(workspace, candidate, label, [sys.executable, '-B', script,
                '--rom', rom, '--symbols', symbols, '--output', candidate / (label + '.json')])
    heap = read(candidate / 'motion-heap.json')
    callbacks = read(candidate / 'bomberman-callbacks.json')
    translation = read(candidate / 'translation-guard.json')
    if (heap['native_fighters_scanned'] != 126 or not heap['all_motion_and_menu_bindings_accounted']
            or not heap['capture_identity_verified'] or heap['rom_sha256'] != identity['rom_sha256']
            or not callbacks['passed'] or callbacks['tests'] != 23 or callbacks['failures'] or callbacks['errors']
            or not translation['passed']
            or not all(row['stack_restored'] for row in translation['rows'])):
        raise ValueError('Native sizing, callback or translation evidence differs')
    if release == 'r17':
        capture = candidate / 'native-capture'
        if not retry_throws:
            stage_native_capture(workspace, candidate, capture)
            write(checkpoint, capture_checkpoint(candidate, callback_script))
        # A repeat uses a fresh folder, keeping partial native traces intact.
        proof = candidate / ('presentation' if not retry_throws else f'presentation-{time.time_ns()}')
        proof.mkdir()
        run(workspace, proof, 'audio', [sys.executable, '-B', ROOT / 'scripts/bomberman/audit_announcer_compiled_v1.py',
            '--capture', candidate, '--source', staged, '--output', proof / 'audio.json'])
        run(workspace, proof, 'uppercut', [sys.executable, '-B', ROOT / 'scripts/bomberman/runtime/aerial_crouch.py',
            '--capture', capture, '--output', proof / 'uppercut', '--uppercut'])
        upper = read(proof / 'uppercut/actor.json')
        if (not upper['passed'] or upper['rom_sha256'] != identity['rom_sha256']
                or set(upper['aerial_crouch']['attacks']['UAIR']) != {'1','-1'}):
            raise ValueError('Missing native up-air contacts')
        run(workspace, proof, 'bomb-floor', [sys.executable, '-B', ROOT / 'scripts/bomberman/verify_bomb_floor.py',
            '--baseline', R10_CAPTURE / 'candidate/R9-native-capture', '--capture', capture,
            '--candidate-label', 'R17', '--output', proof / 'bomb-floor'])
        floor = read(proof / 'bomb-floor/floor.json')
        if not floor['passed'] or floor['R17']['ROM_sha256'] != identity['rom_sha256'] or floor['R9']['ROM_sha256'] != R9:
            raise ValueError('Native R17 placed-bomb floor comparison failed')
    elif release == 'r16':
        if not retry_throws:
            stage_native_capture(workspace, candidate, candidate / 'native-capture')
            write(checkpoint, capture_checkpoint(candidate, callback_script))
        if (digest(candidate / 'native-capture/inputs/bomb.bin') != R14_BOMB
                or previous['prior_bomb_visuals']['item_SHA256'] != R14_BOMB):
            raise ValueError('R16 bomb resource differs from the verified R14 item')
        baseline = (args.baseline_throws or ROOT / 'artifacts/bomberman/r16-hold/r15-control').resolve()
        probe = ROOT / 'scripts/bomberman/runtime/paired_throws.py'
        paired = 'paired-throws' if not retry_throws else f'paired-throws-{time.time_ns()}'
        run(workspace, candidate, paired, [sys.executable, '-B', probe, '--capture',
            candidate / 'native-capture', '--output', candidate / paired, '--baseline', baseline])
        throws = read(candidate / paired / 'summary.json')
        if (not throws['passed'] or throws['rom_sha256'] != identity['rom_sha256'] or throws['baseline_rom_sha256'] != R15
                or not throws['forward'] or not throws['backward']):
            raise ValueError('Incomplete native grab and throw comparison')
    elif release == 'r15':
        capture = candidate / 'native-capture'
        stage_native_capture(workspace, candidate, capture)
        prior = old / 'native-capture'
        if (digest(prior / 'ssb64asm_extra.z64') != R14 or
                digest(prior / 'inputs/bomb.bin') != digest(capture / 'inputs/bomb.bin') or
                digest(capture / 'inputs/bomb.bin') != R14_BOMB):
            raise ValueError('R14 control or unchanged item differs')
        probe = ROOT / 'scripts/bomberman/runtime/aerial_crouch.py'
        baseline_dir = candidate / 'R14-aerial-crouch'
        if args.baseline_aerials:
            baseline_dir.mkdir()
            shutil.copy2(args.baseline_aerials, baseline_dir / 'actor.json')
        else:
            run(workspace, candidate, 'R14-aerial-crouch', [sys.executable, '-B', probe,
                '--capture', prior, '--output', baseline_dir])
        baseline_receipt = baseline_dir / 'actor.json'
        history = read(baseline_receipt)
        if (not history['passed'] or history['rom_sha256'] != R14 or
                history['symbols_sha256'] != digest(prior / 'symbols.log')):
            raise ValueError('R14 aerial/ground controller control differs')
        run(workspace, candidate, 'R15-aerial-crouch', [sys.executable, '-B', probe, '--capture', capture,
            '--output', candidate / 'R15-aerial-crouch', '--baseline-receipt', baseline_receipt])
        movement = read(candidate / 'R15-aerial-crouch/actor.json')
        if (not movement['passed'] or any(movement[key] != identity[key] for key in identity)
                or set(movement['comparison']['aerials']) != set(AERIALS)):
            raise ValueError('Native R15 aerial or crouch qualification differs')
    elif followup:
        if release == 'r10':
            baseline_capture = candidate / 'R9-native-capture'
            stage_native_capture(frozen, old, baseline_capture)
        else:
            control = old if release == 'r11' else R10_CAPTURE / 'candidate'
            baseline_capture = control / 'R9-native-capture'
            if (digest(baseline_capture / 'ssb64asm_extra.z64') != R9 or
                    digest(control / 'native-capture/ssb64asm_extra.z64') != R10):
                raise ValueError('R9 floor and R10 reversal control captures are required')
        capture = candidate / 'native-capture'
        stage_native_capture(workspace, candidate, capture)
        if release in ('r11', 'r12', 'r13'):
            historical = args.baseline_reversal or (old / 'R10-reversal/actor.json' if release in ('r12','r13') else None)
            reversal = check_reversals(workspace, candidate, control / 'native-capture', capture, historical, release)
        run(workspace, candidate, 'bomb-floor', [sys.executable, '-B', ROOT / 'scripts/bomberman/verify_bomb_floor.py',
            '--baseline', baseline_capture, '--capture', capture, '--candidate-label', release.upper(),
            '--output', candidate / 'bomb-floor'])
        floor = read(candidate / 'bomb-floor/floor.json')
        if not floor['passed'] or floor[release.upper()]['ROM_sha256'] != identity['rom_sha256'] or floor['R9']['ROM_sha256'] != R9:
            raise ValueError('Native placed-bomb floor comparison failed')
        if release == 'r14':
            run(workspace, candidate, 'tilt', [sys.executable, '-B', ROOT / 'scripts/bomberman/bomb_tilt.py',
                '--baseline', old / 'native-capture', '--capture', capture, '--output', candidate / 'tilt'])
            tilt = read(candidate / 'tilt/tilt.json')
            if (not tilt['passed'] or tilt['candidate']['rom_sha256'] != identity['rom_sha256']
                    or tilt['baseline']['rom_sha256'] != R13 or len(tilt['release_forms']) != 8
                    or not (candidate / 'tilt' / tilt['preview']).is_file()):
                raise ValueError('Whole-prop release, geometry or capture evidence differs')
        if release in ('r12', 'r13'):
            prior_capture = (old if release == 'r12' else R11_CAPTURE / 'candidate') / 'native-capture'
            if digest(prior_capture / 'ssb64asm_extra.z64') != R11:
                raise ValueError('Qualified R11 smash and wick baseline required')
            run(workspace, candidate, 'wick', [sys.executable, '-B', ROOT / 'scripts/bomberman/bomb_wick.py',
                '--baseline', prior_capture, '--capture', capture, '--output', candidate / 'wick',
                *(['--candidate-label', 'R13'] if release == 'r13' else [])])
            wick = read(candidate / 'wick/wick.json')
            if not wick['passed'] or wick['baseline']['rom_sha256'] != R11 or wick['candidate']['rom_sha256'] != identity['rom_sha256']:
                raise ValueError('Native wick verification differs from the candidate')
            smash_script = ROOT / 'scripts/bomberman/runtime/smash_reach.py'
            old_smashes = candidate / 'R11-smashes'
            previous_smashes = args.baseline_smashes or (old / 'R11-smashes/actor.json' if release == 'r13' else None)
            if previous_smashes:
                old_smashes.mkdir()
                shutil.copy2(previous_smashes, old_smashes / 'actor.json')
            else:
                run(workspace, candidate, 'R11-smashes', [sys.executable, '-B', smash_script,
                    '--capture', prior_capture, '--output', old_smashes])
            historical = read(old_smashes / 'actor.json')
            if (not historical['passed'] or historical['rom_sha256'] != R11 or
                    historical['symbols_sha256'] != digest(prior_capture / 'symbols.log')):
                raise ValueError('Historical native smash receipt belongs to a different ROM')
            label = release.upper() + '-smashes'
            run(workspace, candidate, label, [sys.executable, '-B', smash_script,
                '--capture', capture, '--output', candidate / label, '--baseline-receipt', old_smashes / 'actor.json',
                '--candidate-label', release.upper()])
            smash = read(candidate / label / 'actor.json')
            if not smash['passed'] or smash['rom_sha256'] != identity['rom_sha256'] or set(smash['comparison']) != set(SMASHES):
                raise ValueError('Candidate smash receipt is incomplete')
            if release == 'r13':
                jet_dir = candidate / 'jetpack'
                run(workspace, candidate, 'jetpack', [sys.executable, '-B',
                    ROOT / 'scripts/bomberman/verify_jet_visibility.py', '--baseline', old / 'native-capture',
                    '--capture', capture, '--output', jet_dir])
                jet = read(jet_dir / 'jet.json')
                if not jet['passed'] or jet['baseline']['rom_sha256'] != expected_sha or jet['candidate']['rom_sha256'] != identity['rom_sha256']:
                    raise ValueError('The compiled jetpack comparison is incomplete')
                probe = ROOT / 'scripts/bomberman/runtime/dash_recovery.py'
                baseline = candidate / 'R11-dash-recovery'
                if args.baseline_dash:
                    baseline.mkdir()
                    shutil.copy2(args.baseline_dash, baseline / 'actor.json')
                else:
                    run(workspace, candidate, 'R11-dash-recovery', [sys.executable, '-B', probe,
                        '--capture', prior_capture, '--output', baseline])
                history = read(baseline / 'actor.json')
                if (not history['passed'] or history['rom_sha256'] != R11
                        or history['symbols_sha256'] != digest(prior_capture / 'symbols.log')):
                    raise ValueError('Historical Run+A and Jet fall receipt differs from R11')
                run(workspace, candidate, 'R13-dash-recovery', [sys.executable, '-B', probe,
                    '--capture', capture, '--output', candidate / 'R13-dash-recovery',
                    '--baseline-receipt', baseline / 'actor.json'])
                movement = read(candidate / 'R13-dash-recovery/actor.json')
                if not movement['passed'] or movement['rom_sha256'] != identity['rom_sha256'] or movement['baseline_rom_sha256'] != R11:
                    raise ValueError('Candidate Run+A and recovery receipt is incomplete')
    if release != 'r14':
        suite = 'regressions'
        if retry_throws and (candidate / 'regressions.log').exists():
            suite = f'regressions-{time.time_ns()}'
        run(workspace, candidate, suite, [sys.executable, '-B', '-m', 'unittest', *REGRESSIONS, '-v'], env)
        regressions = (candidate / (suite + '.log')).read_text(errors='replace')
        if not re.search(r'^Ran 79 tests in .*\n\s*OK$', regressions, re.M):
            raise ValueError('Full roster qualification requires 79 passing tests without skips')
    if inventory(staged) != source_inventory or inventory(source) != source_inventory:
        raise ValueError('Matched source package changed during qualification')
    receipt = dict(passed=True, ROM=str(rom), ROM_SHA256=identity['rom_sha256'],
                   symbols_SHA256=identity['symbols_sha256'], baseline_ROM_SHA256=expected_sha,
                   fighter_id=ids['BOMBERMAN'], save_profile='banked96', package_count=29,
                   source_inventory_SHA256=digest(candidate / 'source-inputs.json'),
                   stability_checks=0 if release == 'r14' else 79,
                   native_fighters_sized=126, bomb_callback_checks=callbacks['tests'],
                   motion_heap_bytes=heap['complete_motion_heap_bytes'], null_translation_guard=True,
                   boot_checks_passed=boot['offline_boot_checks_passed'], native_File_delta=delta,
                   hardware_or_live_match_acceptance=False)
    if release == 'r17':
        receipt.update(release='R17', regression_log=suite+'.log', attack_reach=delta['attack_reach']['summary'],
            presentation=proof.name, audio=read(proof / 'audio.json'),
            uppercut_SHA256=digest(proof / 'uppercut/actor.json'),
            bomb_floor_receipt_SHA256=digest(proof / 'bomb-floor/floor.json'))
    elif followup and release not in ('r15', 'r16'):
        receipt['bomb_floor_receipt_SHA256'] = digest(candidate / 'bomb-floor/floor.json')
    if followup:
        receipt['bomb_callback_checker_SHA256'] = digest(callback_script)
    if release == 'r16':
        receipt['release'] = 'R16'
        receipt['regression_log'] = suite + '.log'
        receipt['prior_bomb_visuals'] = previous['prior_bomb_visuals']
        receipt['attack_reach'] = delta['attack_reach']['summary']
        receipt['paired_throws'] = paired + '/summary.json'
        receipt['paired_throws_receipt_SHA256'] = digest(candidate / receipt['paired_throws'])
    if release == 'r15':
        receipt['release'] = 'R15'
        receipt['aerial_crouch_receipt_SHA256'] = digest(candidate / 'R15-aerial-crouch/actor.json')
        receipt['aerial_crouch'] = movement['comparison']
        receipt['prior_bomb_visuals'] = dict(executed_for='R14', ROM_SHA256=R14, item_SHA256=R14_BOMB,
                floor_receipt_SHA256=previous['bomb_floor_receipt_SHA256'], tilt_receipt_SHA256=previous['tilt_receipt_SHA256'])
    if release in ('r11', 'r12', 'r13'):
        receipt['direct_reversal'] = reversal
    if release in ('r12', 'r13'):
        receipt['smash_reach'] = smash['comparison']
        receipt['wick_receipt_SHA256'] = digest(candidate / 'wick/wick.json')
    if release == 'r13':
        receipt['jetpack_receipt_SHA256'] = digest(candidate / 'jetpack/jet.json')
        receipt['dash_and_recovery_receipt_SHA256'] = digest(candidate / 'R13-dash-recovery/actor.json')
    if release == 'r14':
        receipt['tilt_receipt_SHA256'] = digest(candidate / 'tilt/tilt.json')
        receipt['fresh_checks'] = dict(executed_for='R14', ROM_SHA256=identity['rom_sha256'],
                general_stability_checks=0, native_fighters_sized=126, bomb_callbacks=callbacks['tests'],
                bomb_release_forms=len(tilt['release_forms']), bomb_floor_control='R9', geometry_control='R13',
                receipts={name: digest(candidate / name) for name in ('native-File-delta.json',
                'boot.json', 'motion-heap.json', 'bomberman-callbacks.json', 'translation-guard.json',
                'native-capture/owned-aux-graph-v1.json', 'bomb-floor/floor.json', 'tilt/tilt.json')})
        receipt['inherited_checks'] = inherited
    write(candidate / 'qualification.json', receipt)
    print(json.dumps(receipt, indent=2), flush=True)


if __name__ == '__main__':
    main()
