"""Stage and verify R17's menu bindings, packed item and two discrete audio calls."""
import json

from scripts.bomberman import bomb_floor, bomb_gloss, bomb_tilt, bm64_results


VICTORY = 'd0293f5ab1f72f46f5a1b28b83541882223013438fb1bb2737a79dc10cde1ed4'
VOICE = 'sounds/hero_victory_119.aifc'
NAME = 'sounds/announcer.aifc'
FILES = ('main.asm', 'moves_data.asm', 'config.yaml', 'bomb.bin', NAME, VOICE)
MENU = {1: ('VICTORY', 'celebrate'), 2: ('TAUNT', 'stage_clear'),
        3: ('VICTORY', 'celebrate'), 5: ('LOSE', 'quiet'), 10: ('VICTORY', 'celebrate')}


def bindings(source):
    replace = bomb_floor.replace_once
    main = (source / 'main.asm').read_text()
    for index, (slot, event) in MENU.items():
        stem = f'Character.edit_menu_action_parameters(BOMBERMAN,{index},File.BOMBERMAN_ANIM_'
        main = replace(main, stem+'VICTORY,BombermanMoves.quiet,0x1)',
                       stem+slot+',BombermanMoves.'+event+',0x1)')
    moves = (source / 'moves_data.asm').read_text()
    old = 'Moveset.HITBOX(10,0,0,3,0,-1,35,1,1,8,0,0,1,25,0,90,85,0,1)\nMoveset.WAIT(5)'
    _, radius, ticks = bm64_results.UP_HIT
    moves = replace(moves, old, old.replace(',-1,35,', f',-1,{radius},').replace('WAIT(5)', f'WAIT({ticks})'))
    moves = replace(moves, 'stage_clear:', '''celebrate:
Moveset.END_HITBOXES()
dw 0xAC000000
Moveset.WAIT(9)
dw 0xAC000009
Moveset.SFX(Bomberman.FGM.HERO_VICTORY_119)
Moveset.WAIT(87)
dw 0xAC000000
Moveset.END()
stage_clear:''')
    cfg = replace((source / 'config.yaml').read_text(), '7FF3: announcer}', '7FF3: announcer, 7FF4: hero_victory_119}')
    cfg = cfg.rstrip() + '\n  7FF4: {sample_rate: 16000, fgm_type: VOICE, reverb: 0, length: -1, loop: false}\n'
    return {'main.asm': main.encode(), 'moves_data.asm': moves.encode(), 'config.yaml': cfg.encode()}


def stage(source, output, audio, manifest, parent_sha):
    raw = bomb_gloss.stage((source / 'bomb.bin').read_bytes())
    content = bindings(source)
    content.update({'bomb.bin': raw, VOICE: (audio / 'hero_victory_119.aifc').read_bytes(),
                    NAME: (audio / 'announcer.aifc').read_bytes()})
    for name, data in content.items():
        (output / name).write_bytes(data)
        manifest['files'][name] = bomb_floor.sha(data)
    revision = dict(parent_manifest_sha256=parent_sha, clips=list(bm64_results.TICKS),
                    reference_gif_sha256=bomb_gloss.REFERENCE,
                    announcer=json.loads((audio / 'announcer.json').read_bytes()),
                    victory=json.loads((audio / 'hero_victory_119.json').read_bytes()))
    manifest['presentation_revision'] = revision
    bomb = manifest['bomb']
    bomb['sha256'] = bomb['owned_Hero_fireball']['sha256'] = bomb_floor.sha(raw)
    bomb['tilt']['source_bomb_sha256'] = bomb_tilt.R14_BOMB
    bomb['tilt']['bomb_sha256'] = bomb['sha256']
    bomb['tilt']['wick'] = bomb['wick'] = dict(collar_radius=20, collar_top=66,
        stem_base_local=[0,64,0], stem_tip_local=[0,75,0], shaft_diameter=6,
        flame_tip_local=[0,85,0], stem_axis_local=[0,1,0], equator_normal_local=[0,1,0])
    bomb['rendering'] = 'Unlit glossy black shell, pale collar and upper-left reflection. Unchanged blast lists.'


def verify(package, manifest, movement, expected, parent_sha):
    revision = manifest['presentation_revision']
    bomb = manifest['bomb']
    hashes = manifest['files']
    if (revision['parent_manifest_sha256'] != parent_sha or revision['clips'] != list(bm64_results.TICKS)
            or revision['reference_gif_sha256'] != bomb_gloss.REFERENCE
            or hashes[VOICE] != VICTORY or revision['victory']['aifc_sha256'] != VICTORY
            or hashes[NAME] != revision['announcer']['aifc_sha256'] or hashes[NAME] == expected[NAME]
            or hashes['bomb.bin'] != bomb_gloss.R17_BOMB or bomb['sha256'] != bomb_gloss.R17_BOMB
            or bomb['owned_Hero_fireball']['sha256'] != bomb_gloss.R17_BOMB
            or bomb['tilt']['bomb_sha256'] != bomb_gloss.R17_BOMB
            or bomb['tilt']['source_bomb_sha256'] != bomb_tilt.R14_BOMB
            or bomb['tilt']['wick'] != bomb['wick'] or bomb['tilt']['signed_roll_degrees_about_positive_z'] != -20):
        raise ValueError('Incomplete R17 source lineage or sound and prop bindings')
    for slot, ticks in bm64_results.TICKS.items():
        clip = movement['clips'][slot]
        if (clip['ticks'], clip['flags'], clip['loop']) != (ticks, 1, slot == 'LOSE'):
            raise ValueError('Incorrect R17 presentation timing for '+slot)
    expected.update({name: hashes[name] for name in FILES})
    return bomb_gloss.prior((package / 'bomb.bin').read_bytes())
