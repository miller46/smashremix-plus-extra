"""Fast installed-package checks. No Blender, ROM, or shared outputs."""
import hashlib
import json
from pathlib import Path
import re
import unittest
from collections import Counter

from scripts.blitz_humanoid.animation import decode_tracks
from scripts.blitz_humanoid.profile import chain, target
from scripts.scorpion.source_contract import display_triangles
from scripts.scorpion.audit_specials import worlds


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

    def test_solid_blade(self):
        model = (PACKAGE/'character.bin').read_bytes()
        axe = read('displays.json')['displays']['Energon']['12']
        shell = {'ff8911','ffed74','fff398','ff9115','d6470e','ffcd36'}
        edges = Counter()
        for tri in display_triangles(model, axe):
            if bytes(tri[0][6:9]).hex() in shell:
                for a,b in zip(tri,tri[1:]+tri[:1]):
                    edges[tuple(sorted((a[:3],b[:3])))] += 1
        self.assertGreater(len(edges), 70)
        self.assertEqual(set(edges.values()), {2}, 'Open edge in the packed axe bevel')

    def test_boot_exhaust(self):
        model = (PACKAGE/'character.bin').read_bytes()
        displays = read('displays.json')['displays']
        for foot in ('19','24'):
            boot = display_triangles(model, displays['Robot'][foot])
            lengths = []
            for mode in ('Ignition','Jets'):
                combined = display_triangles(model, displays[mode][foot])
                self.assertEqual(boot, combined[:len(boot)])
                lengths.append(max(v[1] for tri in combined[len(boot):] for v in tri))
            self.assertGreater(lengths[1],lengths[0])
        self.assertTrue((PACKAGE/'sounds/thrust.wav').is_file())

    def test_slam(self):
        markers = read('animation_sources.json')['DSMASH']['markers']
        self.assertEqual(markers, {'CHARGE_READY':8,'HIT_ON':15,'HIT_OFF':20})
        data = (PACKAGE/'combat_data.asm').read_text().split('    dsmash:')[1].split('    nair:')[0]
        self.assertEqual(re.findall(r'Moveset.WAIT\((\d+)\)',data), ['9','6','5'])
        self.assertEqual(re.findall(r'Moveset.HITBOX\((\d+),',data), ['10','16','5'])
        profile = read('profile.json')
        tracks = decode_tracks((PACKAGE/'animations/DSMASH.bin').read_bytes(),26)
        pose = worlds(tracks, markers['HIT_ON'], profile)
        for hand,sign in [(6,1),(12,-1)]:
            _,y,z,_ = pose[hand] @ [46,0,0,1]
            self.assertLess(y,110)
            self.assertGreater(sign*z,175)
        for tick in range(49):
            m = worlds(tracks,tick,profile)
            for foot in (19,24):
                for axis in range(3):
                    self.assertLess(abs(m[foot][axis,3]-pose[foot][axis,3]),2)

    def test_launch_tuning(self):
        grabs = (PACKAGE/'grabs_data.asm').read_text()
        self.assertIn('dw 0x34,10,39,95,0,70,0',grabs)
        self.assertIn('dw 0x34,12,38,100,0,74,0',grabs)
        self.assertEqual(grabs.count('interrupted release: no damage'),2)
        self.assertIn('launch:; float32 39.0,114.0', (PACKAGE/'Prime.asm').read_text())


if __name__ == '__main__':
    unittest.main()
