"""Fast installed-package checks. No Blender, ROM, or shared outputs."""
import hashlib
import json
from pathlib import Path
import re
import unittest

from scripts.blitz_humanoid.animation import decode_tracks
from scripts.blitz_humanoid.profile import chain, target
from scripts.scorpion.source_contract import display_triangles


PACKAGE = Path(__file__).resolve().parents[1] / 'extra_characters/Optimus'


def read(name):
    return json.loads((PACKAGE / name).read_bytes())


class OptimusTest(unittest.TestCase):
    def test_matched_package(self):
        for name, expected in read('manifest.json')['files'].items():
            actual = hashlib.sha256((PACKAGE / name).read_bytes()).hexdigest()
            self.assertEqual(actual, expected, name)
        clips = read('animation_sources.json')
        self.assertEqual(set(clips), {p.stem for p in (PACKAGE/'animations').glob('*.bin')})
        refs = {slot for f in PACKAGE.glob('*.asm')
                for slot in re.findall(r'File\.OPTIMUS_ANIM_(\w+)', f.read_text())}
        self.assertEqual(set(clips), refs)
        self.assertEqual(len(clips), 62)
        for slot, info in clips.items():
            self.assertEqual(info['action'], read('bindings.json')[slot]['action'])
            data = (PACKAGE / 'animations' / (slot+'.bin')).read_bytes()
            self.assertEqual(info['sha256'], hashlib.sha256(data).hexdigest(), slot)

    def test_display_pointers(self):
        profile = read('profile.json')
        model = (PACKAGE / 'character.bin').read_bytes()
        main = (PACKAGE / 'main.bin').read_bytes()
        looks = read('displays.json')
        self.assertLess(len(model), 0x3fffc)
        self.assertEqual(len(model), looks['length'])
        self.assertTrue(chain(main, 0x164))
        fields = set(chain(model, 4))
        for p in fields:
            self.assertLess(target(model, p), len(model))
        for k, off in looks['displays']['Robot'].items():
            for lod in ('high_offset', 'low_offset'):
                p = profile['descriptor'][lod] + int(k)*44 + 4
                self.assertIn(p, fields)
                self.assertEqual(target(model, p), off)
        self.assertEqual(set(looks['displays']['Approval']), {'12'})
        self.assertEqual(set(looks['displays']['Energon']), {'12'})
        self.assertEqual(set(looks['displays']['Truck']), {'1'})
        self.assertEqual(profile['joints'][12]['name'], 'hand.R')
        self.assertEqual(profile['joints'][12]['engine_id'], 16)
        self.assertEqual(len(looks['paints']), 4)
        for row in [*looks['displays'].values(), *looks['paints']]:
            for off in row.values():
                self.assertTrue(display_triangles(model, off))

    def test_clocks(self):
        for slot, ticks in [('FOLD', 36), ('DRIVE', 32), ('RAM', 28), ('UNFOLD', 18),
                            ('BOOST', 34), ('AXE', 40), ('TAUNT', 60)]:
            data = (PACKAGE / 'animations' / (slot+'.bin')).read_bytes()
            tracks = decode_tracks(data, 26)
            for track in tracks.values():
                self.assertEqual(track.duration, ticks, slot)
                self.assertEqual(track.loop, slot == 'DRIVE', slot)
        code = (PACKAGE/'Prime.asm').read_text()
        for loc in ('ground', 'air'):
            for key in ('nsp', 'dsp', 'usp'):
                self.assertIn(f'Character.table_patch_start({loc}_{key}, Character.id.OPTIMUS, 4)', code)
        self.assertNotIn('HITBOX(', (PACKAGE/'OptimusTaunt.asm').read_text())


if __name__ == '__main__':
    unittest.main()
