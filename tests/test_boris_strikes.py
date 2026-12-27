"""Release checks that do not require a ROM, Blender or the staging directory."""
import copy
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.boris.melee import load_melee,validate_melee,action_schedule,build_melee_data
from scripts.humanoid.animation import decode_tracks
from scripts.humanoid.bindings import load_bindings
from scripts.humanoid_pipeline import install_outputs
from tests import test_humanoid_pipeline as pipeline

ROOT=Path(__file__).resolve().parents[1]
STORE=ROOT/'roster/boris-strikes'
B=STORE/'Boris'


class Strikes(unittest.TestCase):
    def setUp(self):
        self.config=load_melee(B/'melee.json')
        self.moves={m['slot']:m for m in self.config['moves']}
        self.bindings=load_bindings(B/'animation_sources.json')

    def test_release_delta(self):
        files=json.loads((STORE/'sources.json').read_bytes())
        for path in B.rglob('*'):
            if path.is_file():
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),
                                 files[path.relative_to(B).as_posix()])
        self.assertEqual(len(files),133)
        self.assertEqual(len(self.bindings),83)

    def test_all_windows_and_damage_preserved(self):
        prev=load_melee(ROOT/'roster/r50/Boris/melee.json')
        for m in prev['moves']:
            k=m['slot']
            self.assertEqual(m['markers'],self.moves[k]['markers'])
            self.assertEqual(m['duration'],self.moves[k]['duration'])
            self.assertEqual(m['actions'],self.moves[k]['actions'])
            self.assertEqual([h['damage'] for h in m['hits']],[h['damage'] for h in self.moves[k]['hits']])

    def test_contacts_and_bindings(self):
        data=(B/'melee_data.asm').read_text()
        schedules={}
        for m in [*self.config['moves'],self.config['slap']]:
            k=m['slot']
            self.assertEqual(m['action'],self.bindings[k]['action'])
            if m['action'].startswith('STRIKE_'):
                tracks=decode_tracks((B/'animations'/(k+'.bin')).read_bytes(),26)
                self.assertEqual({tr.duration for tr in tracks.values()},{m['duration']})
            schedules[k]=action_schedule(m,m['markers'].items(),
                dict(source_start=0,source_end=m['duration'],duration_ticks=m['duration'],loop=m['loop']))
        model={'hand_variants':{}}
        for i,size in [(2,1.25),(4,2.0)]:
            for joint,side in [(6,'l'),(12,'r')]:
                model['hand_variants'][f'slapper_{i}x_{side}']=dict(joint=joint,size_class=i,scale=size,display_offset=8*joint)
        asm,report=build_melee_data(self.config,schedules,model)
        self.assertEqual(asm.decode().split('ACTION_SIZE_TABLE:')[1],data.split('ACTION_SIZE_TABLE:')[1])
        self.assertTrue(all(report['moves'][k]['scale']==1 for k in self.moves))
        self.assertEqual(report['moves']['SLAP']['scale'],1.25)
        self.assertEqual([h['foot'] for h in self.moves['DSMASH']['hits']],['right','right'])
        self.assertEqual([h['inside'][3] for h in self.moves['DSMASH']['hits']],[173,-173])

    def test_rejects_mixed_limb_and_invalid_secondary_contacts(self):
        for change in ({'foot':'left'},{'inside':[26,0,0,0,0]},{'inside':[0,0,0,65536,20]}):
            invalid=copy.deepcopy(self.config)
            invalid['moves'][0]['hits'][0].update(change)
            with self.assertRaises(ValueError):
                validate_melee(invalid)

    def test_slap_uses_one_visible_palm_and_an_uncropped_timeline(self):
        for change in ({'actions': [236, 238]}, {'hits': []}, {'hits': [{'hand': 'left'}]}):
            invalid=copy.deepcopy(self.config)
            invalid['slap'].update(change)
            with self.assertRaises(ValueError):
                validate_melee(invalid)
        self.bindings['SLAP'].update(start=1, end=39)
        with tempfile.TemporaryDirectory() as folder:
            bindings=Path(folder)/'animation_sources.json'
            bindings.write_text(json.dumps(self.bindings))
            with self.assertRaises(ValueError):
                load_bindings(bindings)

    def test_special_is_after_knife_and_has_no_projectile(self):
        w=(B/'weapons_data.asm').read_text()
        self.assertIn('constant COUNT(11)',w)
        self.assertLess(w.index('9: throwing_knife'),w.index('slap_record:'))
        entry=w.split('slap_record:')[1].split('firing_rcp90:')[0]
        self.assertNotIn('projectile_',entry)
        self.assertIn('dh 0x00EC, 0x00ED',entry)
        self.assertNotIn('_4X_DISPLAY',(B/'BorisWeaponVisuals.asm').read_text())

    def test_complete_strike_install_and_last_file_rollback(self):
        with tempfile.TemporaryDirectory() as directory:
            stage, package, report, original = pipeline.StagedOutputTests().make_stage(Path(directory))
            (package/'animation_sources.json').write_bytes((B/'animation_sources.json').read_bytes())
            slot = 'animations/SLAP.bin'
            with self.assertRaises(ValueError):
                install_outputs(stage, package)
            blob = (B/slot).read_bytes()
            expected = dict(bytes=len(blob), sha256=hashlib.sha256(blob).hexdigest())
            report['files'][slot] = expected
            (stage/'report.json').write_text(json.dumps(report))
            for bad in (None, blob[:-1], bytes(len(blob))):
                if bad is not None:
                    (stage/slot).write_bytes(bad)
                with self.assertRaises(ValueError):
                    install_outputs(stage, package)
            (stage/slot).write_bytes(blob)
            replace = os.replace

            def fail_on_slap(source, target):
                if Path(target) == package/slot:
                    raise OSError('last animation unavailable')
                replace(source, target)

            with patch('scripts.humanoid_pipeline.os.replace', side_effect=fail_on_slap):
                with self.assertRaisesRegex(OSError, 'last animation unavailable'):
                    install_outputs(stage, package)
            self.assertFalse((package/slot).exists())
            self.assertEqual({key: (package/key).read_bytes() for key in original}, original)
            installed = install_outputs(stage, package)
            self.assertEqual(installed[slot], expected['sha256'])
            self.assertEqual((package/slot).read_bytes(), blob)
