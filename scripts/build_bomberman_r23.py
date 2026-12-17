"""Build the Bomberman appearance pass in an isolated copy of the R22 roster.

Run through scripts/heavy_resource.py. The default assembles and qualifies.
--phase assemble stops after the build receipt. --phase qualify uses that same
ROM, even after an interrupted check, and never invokes the appender or bass.
"""
import argparse
import importlib.util
import os
from pathlib import Path
import re
import shutil
import struct
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.build_bomberman_motion29 import (
    BASELINE, REGRESSIONS, digest, inventory, read, run, stage_native_capture, stage_workspace, write,
)

R22 = ROOT / 'artifacts/cu-r22'
OUTPUT = ROOT / 'artifacts/bomberman-r23-playtest'
R22_SHA = 'c0ac35bcc3f0e0aa92a2f6d4defef51b81be28eb5b991cdcc8b9f4888b092a4b'
R17_INPUTS = ROOT / 'artifacts/bomberman-r17-20261216/candidate/source-inputs.json'
R17_INPUT_SHA = '190daec9c60fb7a03b936440c6d842fe991e1c553ffca24320084ab261e1321f'
FIGHTER = Path('extra_characters/Bomberman')
ROM = 'ssb64asm_extra.z64'
CAPTURE = {ROM: ROM, 'logfile.log': 'symbols.log', 'output.log': 'output.log',
           'src/File.asm': 'File.asm', 'build/sram-layout.json': 'sram-layout.json'}
ATTACKS = ('JAB1', 'JAB2', 'JAB3', 'FTILT', 'UTILT', 'DTILT', 'DASH_ATTACK',
           'FSMASH', 'USMASH', 'DSMASH', 'NAIR', 'FAIR', 'BAIR', 'UAIR', 'DAIR')
MOVES = 'Bomberman.BombermanMoves.'


def check_inputs(package):
    from scripts.bomberman import bm64_package

    old = R22 / 'candidate'
    prior = read(old / 'qualification.json')
    if (not prior['passed'] or prior['ROM_SHA256'] != R22_SHA or digest(old / ROM) != R22_SHA
            or digest(old / 'symbols.log') != prior['symbols_SHA256'] or prior['stability_checks'] != 79
            or digest(R17_INPUTS) != R17_INPUT_SHA):
        raise ValueError('Expected the qualified R22 roster with the released R17 Bomberman')
    before = read(R17_INPUTS)
    if inventory(R22 / 'workspace' / FIGHTER) != before:
        raise ValueError('The frozen R22 Bomberman differs from R17')
    current = bm64_package.guard(package)['files']
    animations = {name for name in before if name.startswith('animations/')}
    changed = {name for name in set(before) | set(current) if current.get(name) != before.get(name)}
    allowed = {'main.asm', 'moves_data.asm', 'BombermanSprites.asm', 'character.bin', 'sprites.bin',
               'source-manifest.json', 'animation_sources.json', bm64_package.PROFILE, bm64_package.SCENE}
    if (len(animations) != 199 or not animations <= current.keys() or changed - allowed - animations
            or not {'character.bin', 'animations/IDLE.bin', bm64_package.SCENE} <= changed):
        raise ValueError(f'Unexpected source delta for the appearance pass: {sorted(changed)}')
    return current, {Path(name).stem for name in changed & animations}


def verify_staged(work, inputs):
    if inventory(work / FIGHTER) != inputs:
        raise ValueError('The staged Bomberman does not match the selected source')
    if inventory(work / 'extra_characters/CuChulainn') != read(R22 / 'candidate/build.json')['package_source_hashes']:
        raise ValueError('Staged Cú Chulainn differs from the R22 release')
    for name, expected in read(BASELINE / 'candidate/package-before.json').items():
        if not name.startswith(('extra_characters/Bomberman/', 'extra_characters/CuChulainn/')):
            if digest(work / name) != expected:
                raise ValueError('Unexpected change to another roster input: ' + name)
    for folder in (work, ROOT):
        if digest(folder / 'src/InputDelay.asm') != digest(ROOT / 'smashremix/src/InputDelay.asm'):
            raise ValueError('Canonical InputDelay required')
    if digest(work / 'smashremix/src/InputDelay.asm') != digest(work / 'src/InputDelay.asm'):
        raise ValueError('Frozen InputDelay differs from its upstream copy')


def check_build(work, out, inputs):
    if read(out / 'source-inputs.json') != inputs:
        raise ValueError('The selected package has changed since assembly')
    for name, result in CAPTURE.items():
        if digest(work / name) != digest(out / result):
            raise ValueError(f'The saved {result} differs from its workspace')
    if digest(work / 'build' / FIGHTER / 'character.bin') != read(out / 'build.json')['processed_body_sha256']:
        raise ValueError('Post-HUD model changed after assembly')
    log = (out / 'output.log').read_text(errors='replace')
    ids = dict(re.findall(r'^([A-Z0-9_]+) ID: (0x[0-9A-Fa-f]+)', log, re.M))
    packages = read(BASELINE / 'candidate/build-receipt.json')['packages']
    for name, kind in packages.items():
        if ids.get(name.upper()) != kind or f'Added Character: {name.upper()}' not in log:
            raise ValueError('Roster registration changed: ' + name)
    layout = read(out / 'sram-layout.json')
    if (len(packages) != 29 or layout['profile'] != 'banked96'
            or layout['identity_SHA256'] != read(R22 / 'candidate/sram-layout.json')['identity_SHA256']
            or digest(out / 'File.asm') != digest(R22 / 'candidate/File.asm')):
        raise ValueError('Expected the unchanged R22 roster, save layout and File aliases')
    info = read(out / 'build.json')
    if (info['rom_sha256'] != digest(out / ROM) or info['symbols_sha256'] != digest(out / 'symbols.log')
            or info['source_inventory_SHA256'] != digest(out / 'source-inputs.json')):
        raise ValueError('Stored build identity mismatch')
    return ids['BOMBERMAN'], info


def assemble(work, out, package, inputs):
    out.mkdir(parents=True, exist_ok=False)
    write(out / 'source-inputs.json', inputs)
    print('Copying the R22 roster into a fresh workspace', flush=True)
    stage_workspace(R22 / 'workspace', work, package)
    verify_staged(work, inputs)
    run(work, out, 'append', [sys.executable, '-B', '-u', 'character_appender.py', '--sram-profile', 'banked96'])
    run(work, out, 'assemble', [os.environ['COMSPEC'], '/d', '/c', 'call patch_extra.bat'])
    for name, result in CAPTURE.items():
        shutil.copy2(work / name, out / result)
    write(out / 'build.json', dict(rom_sha256=digest(out / ROM), symbols_sha256=digest(out / 'symbols.log'),
        processed_body_sha256=digest(work / 'build' / FIGHTER / 'character.bin'),
        source_inventory_SHA256=digest(out / 'source-inputs.json')))


def check_bindings(previous, current, ids):
    """Keep each motion File and flags, allowing idle or hurt expression scripts."""
    def bindings(pair):
        image, labels = pair
        actor = labels['Character.BOMBERMAN_character_struct']
        for kind, pointer, count in [('action', 0x64, image.word(actor + 0x6C)),
                                     ('menu', 0x68, image.word(image.word(actor + 0x70)))]:
            if not 0 < count <= 512:
                raise ValueError('Invalid action descriptor count')
            base = image.word(actor + pointer)
            for i, row in enumerate(struct.iter_unpack('>III', image.block(base, 12 * count))):
                yield (kind, i), row

    old = dict(bindings(previous))
    new = dict(bindings(current))
    names = {}
    for name, address in previous[1].items():
        if address >= 0x80400000:
            names.setdefault(address, []).append(name)
    expressions = {v: k for k, v in current[1].items() if k.startswith(MOVES)}
    updated = []
    if old.keys() != new.keys():
        raise ValueError('Action/menu inventory changed')
    for at, (fid, script, flags) in old.items():
        now, address, options = new[at]
        if (fid, flags) != (now, options):
            raise ValueError(f'Motion File or flags changed at {at}')
        if address == script and script not in names:
            continue
        if any(current[1].get(label) == address for label in names.get(script, [])):
            continue
        if fid not in (ids['ANIM_IDLE'], ids['ANIM_HURT']) or address not in expressions:
            raise ValueError(f'Unexpected script binding change at {at}: {script:#x} -> {address:#x}')
        updated.append([*at, expressions[address]])
    if not any(name == 'action' and new[name, i][0] == ids['ANIM_IDLE'] for name, i, _ in updated):
        raise ValueError('No new idle expression binding')
    return updated


def events(image, labels, slot):
    """Preserve absolute timings even when a wait was split around a face change."""
    start = pc = labels[MOVES + slot]
    tick = 0
    gameplay, faces = [], []
    while pc - start < 320:
        word = image.word(pc)
        size = 20 if word >> 26 == 3 else 4
        if not word:
            return gameplay, faces
        if word >> 26 == 1:
            tick += word & 0xFFFF
        elif word >> 24 == 0xAC:
            faces.append((tick, word & 0xFFFFFF))
        else:
            gameplay.append((tick, bytes(image.block(pc, size))))
        pc += size
    raise ValueError(f'Unterminated command stream for {slot}')


def check_reach(previous, current, ids):
    """Compare every active tick in the 15 compiled normal attack scripts."""
    import numpy as np
    from scripts.bomberman.runtime.audit_pose_contacts import FT, worlds
    from scripts.bomberman.runtime.smash_reach import geometry

    def model(files):
        return geometry(*(files[ids[k]] for k in ('MAIN', 'CHARACTER', 'FILE_SPRITES')), glove_joints=(6, 12))

    models = [model(table) for _, _, table in (previous, current)]
    result = {}
    for slot in ATTACKS:
        control, _ = events(*previous[:2], slot)
        commands, eyes = events(*current[:2], slot)
        if commands != control:
            raise ValueError(f'Compiled combat data or active timing changed for {slot}')
        motion_id = ids['ANIM_' + slot]
        flags = 0x40000001 if slot in ('FSMASH', 'DASH_ATTACK') else 1
        positions, intervals = [], []
        for (fighter, clouds), (_, _, files) in zip(models, (previous, current)):
            raw = bytes(files[motion_id].extract('data'))
            motion = FT.load(fighter, raw, flags=flags)
            if motion['note'] or motion['loop']:
                raise ValueError(f'Invalid packed attack {slot}')
            pose = worlds(fighter, motion)
            scale = struct.unpack_from('>f', fighter.main, fighter.attr)[0]
            path = []
            for i, (tick, data) in enumerate(commands):
                if len(data) != 20:
                    continue
                stop, clear = commands[i+1]
                if clear != bytes.fromhex('18000000') or not tick < stop < len(pose):
                    raise ValueError(f'Unexpected hit window in {slot}')
                joint = (int.from_bytes(data[:4], 'big') >> 13) & 255
                diameter, x, y, z = struct.unpack_from('>Hhhh', data, 4)
                transform = pose[tick:stop, joint-4, :3] * scale
                center = transform @ [x, y, z, 1.]
                body = clouds[joint] @ transform[:, :, :3].transpose(0, 2, 1) + transform[:, None, :, 3]
                if np.linalg.norm(body-center[:, None], axis=2).min(axis=1).max() > diameter/2 + .5:
                    raise ValueError(f'{slot} hitbox detached from the drawn limb')
                if flags & 0x40000000:
                    center[:, 2] += np.asarray(motion['values']['TransN']['tz'][tick:stop]) * scale
                path.extend(center)
                if not positions:
                    intervals.append([tick, stop-1])
            if not path:
                raise ValueError(f'Missing attack in {slot}')
            positions.append(np.array(path))
        shift = float(np.linalg.norm(positions[0] - positions[1], axis=1).max())
        if shift != 0:
            raise ValueError(f'{slot} active centers moved by {shift} stage units')
        result[slot] = dict(active=intervals, expressions=eyes, max_center_displacement=shift)
    return result


def compare(work, out, changed, fighter_id):
    from tests.blitz_mips import symbols
    from tests.css_native_files import compiled_file_table, compiled_fighter_count
    from tests.test_css_preview_runtime import CssRom
    from scripts.bomberman.runtime.verify_air_landing_timing import verify as landing

    package = work / FIGHTER
    old = R22 / 'candidate'
    previous = CssRom(old / ROM), symbols(old / 'symbols.log')
    current = CssRom(out / ROM), symbols(out / 'symbols.log')
    image, labels = current
    prior, files = compiled_file_table(previous[0]), compiled_file_table(image)
    if len(prior) != 8357 or len(files) != len(prior) or compiled_fighter_count(labels) != 126:
        raise ValueError('R22 native roster or File table changed')
    ids = {name: int(value, 16) for name, value in re.findall(
        r'constant BOMBERMAN_(\w+)\(0x([0-9a-fA-F]+)\)', (out / 'File.asm').read_text())}
    aliases = {k[5:]: fid for k, fid in ids.items() if k.startswith('ANIM_')}
    actor = labels['Character.BOMBERMAN_character_struct']
    if image.fighter_id(actor) != int(fighter_id, 16) or len(set(aliases.values())) != 199:
        raise ValueError('Compiled Bomberman ID or motion inventory differs')
    for offset, key in [(0, 'MAIN'), (12, 'CHARACTER'), (0x14, 'FILE_BOMB'), (0x18, 'FILE_SPRITES')]:
        if image.word(actor + offset) != ids[key]:
            raise ValueError('Unexpected Bomberman resource binding for ' + key)
    for slot, fid in aliases.items():
        if files[fid].extract('data') != (package / 'animations' / (slot + '.bin')).read_bytes():
            raise ValueError('Motion differs from the source package: ' + slot)
    for key, path in [('CHARACTER', work / 'build' / FIGHTER / 'character.bin'),
                      ('FILE_BOMB', package / 'bomb.bin'), ('FILE_SPRITES', package / 'sprites.bin')]:
        if files[ids[key]].extract('data') != path.read_bytes():
            raise ValueError('Unmatched assembled payload: ' + key)
    expected = {aliases[k] for k in changed}
    actual = set()
    for index, (before, after) in enumerate(zip(prior, files, strict=True)):
        if (before.idx, before.res) != (after.idx, after.res):
            raise ValueError(f'Native dependencies changed for File {index}')
        if index in expected:
            first = next((i for i in range(0, len(after.data), 4) if any(after.data[i:i+4])), None)
            if first is None or first != after.tbl:
                raise ValueError(f'Unexpected relocation head for motion File {index}')
        elif before.tbl != after.tbl:
            raise ValueError(f'Native relocation table changed for File {index}')
        if before.data != after.data:
            actual.add(index)
    expected.add(ids['CHARACTER'])
    if digest(package / 'sprites.bin') != read(R17_INPUTS)['sprites.bin']:
        expected.add(ids['FILE_SPRITES'])
    if actual != expected:
        raise ValueError(f'Unexplained native File differences: {sorted(actual ^ expected)}')
    bindings = check_bindings(previous, current, ids)
    reach = check_reach((*previous, prior), (*current, files), ids)
    landing_data = landing(out / ROM, labels, aliases, package)
    print('Active hit centers, largest change in stage units:',
          max(row['max_center_displacement'] for row in reach.values()), flush=True)
    return dict(native_File_count=len(files), unchanged_native_Files=len(files)-len(actual),
                changed_native_Files=sorted(actual), changed_motions=sorted(changed),
                verified_animations=len(aliases), expression_bindings=bindings, attack_reach=reach,
                landing_timing=landing_data, processed_character_sha256=digest(work / 'build' / FIGHTER / 'character.bin'))


def qualify(work, out, identity, changed, fighter_id):
    # Run native tools on the captured build. Reuse only successful, hash-matched
    # checks if a later check was interrupted. Failed attempt logs are retained.
    sys.path[:0] = [str(ROOT), str(ROOT / 'tests'), str(ROOT / 'scripts/ssb64_model')]
    rom, syms = out / ROM, out / 'symbols.log'
    runtime = work / 'scripts/bomberman/runtime'
    fighter_tools = ROOT / 'scripts/bomberman'
    delta = compare(work, out, changed, fighter_id)
    write(out / 'native-File-delta.json', delta)
    spec = importlib.util.spec_from_file_location('full_roster_boot_check',
                                                  BASELINE / 'candidate/full_roster_boot_check.py')
    boot = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(boot)
    boot.ROOT = work
    report = boot.audit(rom, syms)
    if not report['offline_boot_checks_passed'] or report['rom_sha256'] != identity['rom_sha256']:
        raise ValueError('Boot check failed for the assembled image')
    write(out / 'boot.json', report)
    boot.write_profile(report, out)

    def check(name, args, product, env=None):
        stamp = out / (name + '-passed.json')
        expected = dict(build=identity, args=list(map(str, args)))
        if Path(args[0]).is_file():
            expected['checker'] = digest(Path(args[0]))
        if name == 'uppercut':
            expected['draw_check'] = digest(fighter_tools / 'runtime/check_arena.py')
        if stamp.exists() and product.is_file() and read(stamp) == dict(expected, result=digest(product)):
            print('Reusing verified', name, flush=True)
            return
        suffix = '' if not (out / (name + '.log')).exists() else '-' + str(time.time_ns())
        run(work, out, name + suffix, [sys.executable, '-B', *args], env)
        log = out / (name + suffix + '.log')
        if name == 'regressions':
            if not re.search(r'^Ran 79 tests in .*\n\s*OK$', log.read_text(errors='replace'), re.M):
                raise ValueError('Expected all 79 roster checks to pass')
            if log != product:
                (out / name).with_suffix('.log').rename(out / f'old-{time.time_ns()}.log')
                shutil.copy2(log, product)
        write(stamp, dict(expected, result=digest(product)))

    for name, script in [('motion-heap', runtime / 'verify_playtest_heap_v1.py'),
                         ('bomberman-callbacks', fighter_tools / 'runtime/check_playtest_feedback_v1.py'),
                         ('translation-guard', runtime / 'check_translation_guard_v1.py')]:
        result = out / (name + '.json')
        check(name, [script, '--rom', rom, '--symbols', syms, '--output', result], result)
    heap = read(out / 'motion-heap.json')
    callbacks = read(out / 'bomberman-callbacks.json')
    translation = read(out / 'translation-guard.json')
    if (heap['native_fighters_scanned'] != 126 or not heap['all_motion_and_menu_bindings_accounted']
            or not heap['capture_identity_verified'] or heap['rom_sha256'] != identity['rom_sha256']
            or not callbacks['passed'] or callbacks['tests'] != 23 or callbacks['failures'] or callbacks['errors']
            or not translation['passed'] or translation['rom_sha256'] != identity['rom_sha256']
            or not all(row['stack_restored'] for row in translation['rows'])):
        raise ValueError('Heap, bomb or translation regression')
    audio_path = out / 'audio.json'
    check('audio', [fighter_tools / 'audit_announcer_compiled_v1.py', '--capture', out,
                    '--source', work / FIGHTER, '--output', audio_path], audio_path)
    audio = read(audio_path)
    if not audio['passed'] or audio['ROM_sha256'] != identity['rom_sha256']:
        raise ValueError('Audio evidence does not match the build')
    capture = out / 'native-capture'
    if not capture.exists():
        pending = out / ('capture-' + str(time.time_ns()))
        stage_native_capture(work, out, pending)
        pending.rename(capture)
    graph = read(capture / 'owned-aux-graph-v1.json')
    if (not graph['passed'] or graph['rom_sha256'] != identity['rom_sha256']
            or read(capture / 'build.json') != identity or digest(capture / ROM) != identity['rom_sha256']
            or digest(capture / 'symbols.log') != identity['symbols_sha256']
            or read(capture / 'qualification-v1/motion-heap.json') != heap):
        raise ValueError('Native actor inputs differ from assembly')
    actors = {}
    for name, script, argv in [('reversal', 'probe_native_run_stop_v1.py', ['--direct-reversal', 'right']),
                               ('uppercut', 'runtime/aerial_crouch.py', ['--uppercut', '--arena'])]:
        target = out / name
        receipt = target / 'actor.json'
        stamp = out / (name + '-passed.json')
        if target.exists() and (not stamp.exists() or not receipt.exists()
                                or read(stamp)['result'] != digest(receipt)
                                or read(stamp)['checker'] != digest(fighter_tools / script)
                                or (name == 'uppercut' and read(stamp).get('draw_check')
                                    != digest(fighter_tools / 'runtime/check_arena.py'))):
            target.rename(out / (name + '-' + str(time.time_ns())))
        check(name, [fighter_tools / script, '--capture', capture, '--output', target, *argv], receipt)
        row = read(receipt)
        if (not row['passed'] or row['rom_sha256'] != identity['rom_sha256']
                or row['symbols_sha256'] != identity['symbols_sha256']):
            raise ValueError('Unmatched native ' + name)
        if name == 'reversal':
            if row['direct_reversal']['outcome'] != 'turned-both-ways':
                raise ValueError('Failed run reversal')
        elif (set(row['aerial_crouch']['attacks']['UAIR']) != {'1', '-1'}
              or set(row['arena_idle']) != {'1', '-1'} or any(len(v) != 19 for v in row['arena_idle'].values())):
            raise ValueError('Missing mirrored uppercut or idle draw trace')
        actors[name] = digest(receipt)
    env = os.environ.copy()
    for prefix in ('CSS', 'TAGTEAM', 'SRAM96'):
        env[prefix + '_TEST_ROM'] = str(rom)
        env[prefix + '_TEST_SYMBOLS'] = str(syms)
    check('regressions', ['-m', 'unittest', *REGRESSIONS, '-v'], out / 'regressions.log', env)
    return dict(passed=True, release='R23', ROM=str(rom), ROM_SHA256=identity['rom_sha256'],
                symbols_SHA256=identity['symbols_sha256'], baseline_ROM_SHA256=R22_SHA,
                source_inventory_SHA256=identity['source_inventory_SHA256'], package_count=29,
                fighter_id=fighter_id, save_profile='banked96', audio=audio, native_receipts=actors,
                motion_heap_bytes=heap['complete_motion_heap_bytes'], native_fighters_sized=126,
                main_with_dependencies=heap['main_with_dependencies'], null_translation_guard=True,
                boot_checks_passed=True, stability_checks=79, bomb_callback_checks=23,
                live_tested=False, **delta)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=OUTPUT)
    parser.add_argument('--phase', choices=['assemble', 'qualify', 'all'], default='all')
    args = parser.parse_args()
    package, dest = args.package.resolve(), args.output.resolve()
    if os.environ.get('BLITZ_HEAVY_LOCK_HELD') != '1':
        parser.error('Use scripts/heavy_resource.py')
    if (not dest.is_relative_to(ROOT / 'artifacts') or dest.is_relative_to(R22)
            or dest.is_relative_to(package) or dest.exists() != (args.phase == 'qualify')):
        parser.error('Use a fresh artifacts folder for assembly or the same completed build to resume checks')
    work, out = dest / 'workspace', dest / 'candidate'
    if (out / 'qualification.json').exists():
        parser.error('This release is already qualified')
    inputs, changed = check_inputs(package)
    if args.phase != 'qualify':
        assemble(work, out, package, inputs)
    verify_staged(work, inputs)
    fighter_id, info = check_build(work, out, inputs)
    print('Assembled Bomberman', fighter_id, info['rom_sha256'], flush=True)
    if args.phase == 'assemble':
        return
    report = qualify(work, out, info, changed, fighter_id)
    if (inventory(package) != inputs or inventory(work / FIGHTER) != inputs
            or check_build(work, out, inputs) != (fighter_id, info)):
        raise ValueError('Package or assembled image changed during verification')
    write(out / 'qualification.json', report)
    print('Qualified offline', out / 'qualification.json', flush=True)


if __name__ == '__main__':
    main()
