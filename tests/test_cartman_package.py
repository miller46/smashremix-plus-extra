"""Fast source-package checks. Candidate verification also probes the assembled ROM."""
import hashlib
import json
from pathlib import Path
import unittest

from PIL import Image
import yaml

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / 'extra_characters' / 'Cartman'


def read(name):
    return json.loads((PKG / name).read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class CartmanPackageTests(unittest.TestCase):
    def test_matched_artifacts(self):
        manifest = read('manifest.json')
        self.assertEqual(manifest['library'], digest(PKG.parent / '_BaseHuman' / 'motions.blend'))
        for k in ('cartman.blend', 'bindings.json', 'profile.json', 'source.json',
                  'main.bin', 'character.bin', 'main.asm', 'moves_data.asm', 'grabs_data.asm'):
            self.assertIn(k, manifest['files'])
        for rel, expected in manifest['files'].items():
            with self.subTest(path=rel):
                self.assertEqual(digest(PKG / rel), expected)
        for name in ('CartmanSky.asm', 'CartmanSpecial.asm'):
            self.assertEqual(digest(ROOT / 'scripts' / 'cartman' / name), digest(PKG / name))

    def test_actions(self):
        clips = read('animation_sources.json')
        bindings = read('bindings.json')
        self.assertEqual(set(bindings), set(clips))
        self.assertEqual(set(clips), {p.stem for p in (PKG / 'animations').glob('*.bin')})
        self.assertTrue({'NSP_GROUND', 'NSP_AIR', 'DSP_GROUND', 'DSP_AIR', 'USP_GROUND', 'USP_AIR',
                         'FALL_SPECIAL', 'LANDING_SPECIAL', 'GRAB_PULL', 'MENU_SELECTED'} <= set(clips))
        self.assertEqual(len(clips), 62)
        for k, clip in clips.items():
            with self.subTest(action=k):
                self.assertEqual(bindings[k], dict(action='CARTMAN_' + k, loop=clip['loop']))
                self.assertEqual(clip['sha256'], digest(PKG / 'animations' / (k + '.bin')))
                m = clip['markers']
                for tick in m.values():
                    self.assertTrue(0 <= tick <= clip['duration_ticks'])
                if 'HIT_ON' in m:
                    self.assertLess(m['HIT_ON'], m['HIT_OFF'])
        self.assertEqual(clips['THROW_F']['markers']['RELEASE'], 16)
        self.assertEqual(clips['THROW_B']['markers']['RELEASE'], 18)

    def test_weight_gain_markers_and_props(self):
        clips = read('animation_sources.json')
        moves = (PKG / 'moves_data.asm').read_text()
        for variant in ('GROUND', 'AIR'):
            m = clips['DSP_' + variant]['markers']
            self.assertLess(m['LIFT'], m['GULP'])
            self.assertLess(m['GULP'], m['FLEX'])
            self.assertEqual(m['GULP'], 26)
            self.assertIn(f"constant GULP({m['GULP']})", moves)
            body = moves.split('dsp_' + variant.lower() + ':')[1].split('Moveset.END()')[0]
            self.assertNotIn('HITBOX(', body)
            self.assertEqual(body.count('VOICE_2(Cartman.FGM.BEEFCAKE)'), 1)
        for rel in ('additions/suits.yaml', 'suits.asm'):
            self.assertEqual(digest(ROOT / 'scripts/cartman' / rel), digest(PKG / rel))

    def test_smash_contacts(self):
        data = (PKG / 'combat_data.asm').read_text()
        clips = read('animation_sources.json')
        for key, joints, damage, window in (
            ('FSMASH', [6, 0], 18, (14, 20)),
            ('USMASH', [12, 12, 0], 16, (11, 19)),
            ('DSMASH', [23, 28, 0], 16, (12, 31)),
        ):
            body = data.split(key.lower() + ':')[1].split('Moveset.END()')[0]
            boxes = [line.split('(')[1].split(',') for line in body.splitlines() if 'Moveset.HITBOX(' in line]
            self.assertEqual([int(box[0]) for box in boxes], joints)
            self.assertEqual({int(box[9]) for box in boxes}, {damage})
            self.assertTrue(all(int(box[6]) >= 160 for box in boxes))
            markers = clips[key]['markers']
            self.assertLess(markers['CHARGE_READY'], markers['HIT_ON'])
            self.assertEqual((markers['HIT_ON'], markers['HIT_OFF']), window)

    def test_expressions_and_recovery(self):
        from scripts.cartman.expressions import BEATS, COUNT, FACES, OFFSET, table
        import struct
        self.assertEqual(OFFSET, 0xe8)
        raw = (PKG/'character.bin').read_bytes()
        start = raw.index(b'CTM1') + OFFSET
        self.assertEqual(raw[start:start + COUNT*8], table())
        clips = read('animation_sources.json')
        self.assertNotIn('TAUNT', BEATS)
        self.assertEqual(len(FACES), 6)
        for key, (_, first, switch, stop, a, b) in BEATS.items():
            self.assertTrue(0 <= first < switch < stop <= clips[key]['duration_ticks'], key)
            self.assertTrue(a in FACES and b in FACES)
        for status in range(0xca, 0xcf):
            self.assertEqual(struct.unpack_from('>HHHBB',table(),status*8),
                             struct.unpack_from('>HHHBB',table(),0xcc*8))
        self.assertIn('float32 44.0,126.0', (PKG/'moves_data.asm').read_text())

    def test_menu_and_sound(self):
        cfg = yaml.safe_load((PKG / 'config.yaml').read_text())
        self.assertEqual(cfg['num_costumes'], 4)
        confirm = cfg['definitions']['select_pose']
        menu = (PKG / 'menus_data.asm').read_text()
        self.assertIn('CARTMAN,0,File.CARTMAN_ANIM_MENU_WAIT,', menu)
        self.assertIn(f'CARTMAN,{confirm},File.CARTMAN_ANIM_MENU_SELECTED,', menu)
        for name, size in [('portrait', (32,32)), ('portrait_flash', (32,32)), ('hud', (30,20)),
                           *[('stock_icon_' + str(i), (8,10)) for i in range(4)]]:
            with Image.open(PKG / (name + '.png')) as im:
                self.assertEqual(im.size, size)
                self.assertTrue(im.getbbox())
        sounds = read('audio.json')
        self.assertEqual(set(cfg['sounds'].values()), set(sounds))
        self.assertEqual(set(sounds), {'effort', 'hurt', 'beefcake', 'authority'})
        for name, audio in sounds.items():
            self.assertEqual(audio['sha256'], digest(PKG / 'sounds' / (name + '.aifc')))


if __name__ == '__main__':
    unittest.main()
