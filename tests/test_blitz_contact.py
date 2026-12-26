"""Motion contracts for the installed Blitz line play and airborne hits."""
import json
from pathlib import Path
import unittest

import numpy as np

from scripts.blitz.audit_movement_boundaries_v1 import pose
from scripts.blitz_humanoid.animation import decode_tracks

PACKAGE = Path(__file__).resolve().parents[1] / 'extra_characters/Blitz'
ANGLES = ('_LOW', '_MID_LOW', '', '_MID_HIGH', '_HIGH')
TILTS = tuple('FTILT' + suffix for suffix in ANGLES)
SMASHES = tuple('FSMASH' + suffix for suffix in ANGLES)
GROUND = (*TILTS, 'UTILT', 'DTILT', *SMASHES, 'USMASH', 'DSMASH')
AIRS = tuple(k + 'AIR' for k in 'NFBUD')
LANDINGS = tuple('LANDING_AIR_' + k for k in 'NFBUD')


class BlitzContactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        joints = json.loads((PACKAGE / 'profile.json').read_bytes())['joints']
        cls.pos = {}
        cls.cleats = {}
        for slot in (*GROUND, *AIRS, *LANDINGS, 'FALL', 'IDLE', 'CROUCH_IDLE'):
            tracks = decode_tracks((PACKAGE / 'animations' / (slot + '.bin')).read_bytes(),
                                   len(joints))
            world = np.stack([pose(tracks, joints, t)[0] for t in range(tracks[0].duration+1)])
            if slot == 'DAIR':
                cls.cleats = {j['name']: world[:, j['index'], :3, :3] for j in joints
                              if j['name'].startswith('foot.')}
            cls.pos[slot] = {j['name']: world[:, j['index'], :3, 3] for j in joints}

    def test_attack_boundaries(self):
        for slot in (*GROUND, *AIRS, *LANDINGS):
            finish = 'FALL' if slot in AIRS else 'IDLE'
            first = 'CROUCH_IDLE' if slot == 'DTILT' else finish
            for joint, points in self.pos[slot].items():
                with self.subTest(slot=slot, joint=joint):
                    np.testing.assert_allclose(points[-1], self.pos[finish][joint][0], atol=2)
                    if slot not in LANDINGS:
                        np.testing.assert_allclose(points[0], self.pos[first][joint][0], atol=2)

    def test_club_cuts_down_across_all_five_lines(self):
        heights = []
        for slot in TILTS:
            p = self.pos[slot]
            swing = p['hand.R'][8:14]
            with self.subTest(slot=slot):
                self.assertGreater(swing[0, 1] - swing[-1, 1], 65)
                self.assertGreater(swing[:, 2].max(), 300)
                self.assertLess(np.ptp(p['foot.L'][8:14], axis=0).max(), 5)
                heights.append(swing[2, 1])
        self.assertTrue(np.all(np.diff(heights) > 36))

    def test_rip_and_ankle_pick(self):
        rip = self.pos['UTILT']['hand.R'][8:15]
        pick = self.pos['DTILT']['hand.R'][7:13]
        self.assertGreater(rip[:, 1].max(), 630)
        self.assertGreater(rip[0, 2] - rip[-1, 2], 175)
        self.assertLess(pick[:, 1].max(), 145)
        self.assertGreater(pick[:, 2].max(), 320)
        self.assertGreater(pick[-1, 1] - pick[:, 1].min(), 20)

    def test_drive_blocks_with_both_hands_and_keeps_back_foot_down(self):
        for slot in SMASHES:
            p = self.pos[slot]
            with self.subTest(slot=slot):
                self.assertLess(p['foot.R'][13:23, 1].max(), 50)
                self.assertLess(p['foot.L'][4:13, 1].max(), 85)
                self.assertGreater(p['hand.L'][16:23, 2].max(), 300)
                self.assertGreater(p['hand.R'][16:23, 2].max(), 385)
                self.assertLess(p['pelvis'][10, 1], 285)

    def test_double_drive_and_low_cut(self):
        p = self.pos['USMASH']
        feet = p['foot.L'][13:21, 1] - p['foot.R'][13:21, 1]
        self.assertLess(abs(feet).max(), 24)
        self.assertGreater(p['hand.L'][13:21, 1].max(), 700)
        cut = self.pos['DSMASH']
        self.assertLess(cut['pelvis'][14:24, 1].max(), 280)
        self.assertLess(cut['hand.L'][14:24, 1].max(), 290)

    def test_truck_wrap_and_blindside(self):
        check = self.pos['NAIR']
        self.assertGreater(check['hand.L'][7:23, 2].max(), 225)
        self.assertGreater(np.ptp(check['hand.L'][7:23, 1]), 95)
        dive = self.pos['FAIR']
        self.assertGreater(dive['spine'][10:20, 2].max(), 125)
        span = dive['hand.L'][:, 0] - dive['hand.R'][:, 0]
        self.assertGreater(span[10] - span[19], 120)
        back = self.pos['BAIR']['hand.L'][8:17]
        self.assertLess(back[:, 2].max(), -250)
        self.assertGreater(back[0, 1] - back[-1, 1], 115)

    def test_interception_tuck_and_pile_driver(self):
        catch = self.pos['UAIR']
        self.assertGreater(catch['hand.R'][7:18, 1].max(), 760)
        self.assertLess(catch['hand.R'][25, 1], 405)
        seat = self.pos['DAIR']['pelvis'][:, 1]
        self.assertIn(int(seat.argmin()), range(12, 25))
        self.assertGreater(seat[5] - seat.min(), 185)
        self.assertGreater(seat[29] - seat.min(), 100)

    def test_cut_steps_through_and_air_kick_keeps_its_axis(self):
        sweep = self.pos['DSMASH']
        self.assertLess(abs(np.diff(sweep['foot.L'][12:16, 2])).max(), 32)
        self.assertGreater(sweep['foot.R'][18, 1], 65)
        self.assertGreater(sweep['foot.L'][26, 1], 55)
        for side in 'LR':
            rotations = self.cleats['foot.' + side]
            trace = np.sum(rotations[1:] * rotations[:-1], axis=(1, 2))
            angle = np.arccos(np.clip((trace-1)/2, -1, 1))
            self.assertLess(np.degrees(angle).max(), 65)

    def test_landings_absorb_the_impact(self):
        for slot in LANDINGS:
            with self.subTest(slot=slot):
                y = self.pos[slot]['pelvis'][:, 1]
                self.assertIn(int(y.argmin()), range(2, 5))
                self.assertGreater(y[0] - y.min(), 20)
                self.assertGreater(y[-1] - y.min(), 85)
        self.assertLess(self.pos['LANDING_AIR_F']['hand.R'][3, 1], 90)


if __name__ == '__main__':
    unittest.main()
