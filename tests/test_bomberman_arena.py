"""The approved combat remains compatible with the rounder arena model."""
from pathlib import Path
import struct
import unittest

import numpy as np

from scripts.bomberman import bm64_acting, bm64_appearance, bm64_motion_v1, bm64_package, render_preview

TRANSLATION_TOL = render_preview.FT.WRITE_TOL[1]


class BombermanArena(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package = Path(__file__).resolve().parents[1] / 'extra_characters/Bomberman'
        cls.data = bm64_package.guard(cls.package)
        if 'arena_revision' not in cls.data['manifest']:
            raise unittest.SkipTest('Pre-arena model')
        cls.fighter = render_preview.native_fighter(cls.package)
        cls.clips = render_preview.clip_data(cls.package, cls.fighter, list(bm64_motion_v1.CLIPS))

    def test_spring_tracks_and_seams(self):
        for slot, (meta, frames) in self.clips.items():
            with self.subTest(slot=slot):
                times = len(frames)-1
                expected = 216 if slot == 'IDLE' else bm64_motion_v1.CLIP_TICKS[slot]
                self.assertEqual(times, expected)
                matrices = np.array([world for world, _ in frames])
                neck = np.linalg.solve(matrices[:, 2], matrices[:, 7])
                flex = neck[:, [0, 2], 3]
                goal = [bm64_acting.flex(slot, t) for t in range(times + 1)]
                np.testing.assert_allclose(flex, goal, atol=TRANSLATION_TOL)
                self.assertGreater(np.ptp(flex[:, 0]), 1.8)
                # The movement stays bounded to the ball radius even at reversal.
                tip = np.array([0, 76, -51])
                self.assertLess(np.max(np.linalg.norm(bm64_appearance.BALL-tip+
                    np.c_[np.zeros(len(frames)),flex],axis=1)), 16)
                if meta['loop']:
                    np.testing.assert_allclose(matrices[0], matrices[-1], atol=.04)

    def test_head_counter_translation(self):
        rig = bm64_motion_v1.Rig(self.fighter)
        for slot, (_, frames) in self.clips.items():
            with self.subTest(slot=slot):
                if slot == 'IDLE':
                    poses = [bm64_acting.idle(t) for t in range(len(frames))]
                else:
                    poses = bm64_motion_v1.frames(slot)
                centers = []
                for p in poses:
                    local, _ = rig.solve(p, 'pelvis' if slot in bm64_motion_v1.AIR else 'world')
                    centers.append((local[7] @ local[8])[:3,3])
                world = np.asarray([w for w, _ in frames])
                np.testing.assert_allclose(np.linalg.solve(world[:,2],world[:,8])[:,:3,3], centers,
                                           atol=TRANSLATION_TOL)

    def test_sole_contacts(self):
        body = (self.package / 'character.bin').read_bytes()
        for detail, boots in [('hi', bm64_appearance.VERTS), ('lo', bm64_appearance.LO_BOOTS)]:
            for foot in (18, 23):
                start, count = boots[foot]
                rest = np.array(self.fighter.details[detail]['joints'][foot].world)
                vertices = [struct.unpack_from('>3h', body, start + i*16) for i in range(count)]
                base = [v for v in vertices if rest[1] @ [*v, 1] < 2]
                self.assertEqual(len(base), 4)
                for v in base:
                    self.assertEqual(tuple(bm64_appearance.fit(foot, v, rest)), v)

    def test_display_turn_is_mirrored_and_temporary(self):
        for slot in render_preview.GLANCE:
            with self.subTest(slot=slot):
                for pose in self.clips[slot][1]:
                    world = pose[0].copy()
                    for facing in (-1, 1):
                        shown, _ = render_preview.display_pose(pose, slot, facing*np.pi/2)
                        relative = np.linalg.solve(shown[7], shown[8])
                        self.assertGreaterEqual(facing * relative[2, 0], -1e-7)
                        np.testing.assert_allclose(shown[:, :3, 3], world[:, :3, 3], atol=1e-6)
                    np.testing.assert_array_equal(world, pose[0])

    def test_planted_feet_and_gloves(self):
        rig = bm64_motion_v1.Rig(self.fighter)
        for slot in ('IDLE','WALK','RUN','DASH','BRAKE','TURN','RUN_TURN','LAND','JUMP_SQUAT'):
            with self.subTest(slot=slot):
                lows = [min((pts @ world[joint][1]).min() for joint,pts in rig.soles.items())
                        for world,_ in self.clips[slot][1]]
                self.assertLess(max(lows), TRANSLATION_TOL)
                # The rounded upper rolls onto the toe in a sprint. Keep its
                # deepest point within half a pixel at a 96px helmet height.
                self.assertLess(-min(lows) * 96 / bm64_motion_v1.HEIGHT, .5)
        glove = [np.linalg.norm(w[6,:3,3]-w[12,:3,3]) for w,_ in self.clips['IDLE'][1]]
        self.assertLess(max(glove[129],glove[143]),41)
        self.assertGreater(glove[136],glove[129]+7)
        self.assertGreater(glove[-1],70)

    def test_expression_sequence(self):
        events = render_preview.VisualEvents(self.package)
        for slot, sequence in {
            'IDLE': [(0,0),(79,0),(80,1),(84,1),(85,0),(296,1),(301,0)],
            'HURT': [(0,3),(4,2),(14,1),(18,0)],
            'TAUNT': [(0,0),(6,9),(97,0)],
            'VICTORY': [(9,9),(96,0)],
            'FSMASH': [(0,1),(3,10),(18,10),(19,0)],
            'USMASH': [(0,1),(3,10),(19,10),(20,0)],
            'DSMASH': [(0,1),(3,10),(27,10),(28,0)]
        }.items():
            for tick,face in sequence:
                with self.subTest(slot=slot, tick=tick):
                    self.assertEqual(events.state(slot,tick)[0],face)
