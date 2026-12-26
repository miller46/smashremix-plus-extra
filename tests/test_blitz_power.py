"""Player-facing pose and ball checks on the installed Blitz resources."""
import json
import re
import struct
import unittest
from pathlib import Path

import numpy as np

from scripts.blitz.audit_movement_boundaries_v1 import pose
from scripts.blitz_humanoid.animation import decode_tracks
from scripts.blitz_humanoid.model import translation_matrix
from scripts.blitz_humanoid.profile import target

PACKAGE = Path(__file__).resolve().parents[1] / "extra_characters/Blitz"
FORWARD = ("FSMASH_LOW", "FSMASH_MID_LOW", "FSMASH", "FSMASH_MID_HIGH", "FSMASH_HIGH")


class BlitzPowerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        profile = json.loads((PACKAGE / "profile.json").read_bytes())
        joints = profile["joints"]
        cls.joint = {j["name"]: j["index"] for j in joints}
        cls.clips = {}
        for slot in (*FORWARD, "USMASH", "DSMASH", "IDLE", "NSP_GROUND", "NSP_AIR"):
            tracks = decode_tracks((PACKAGE / "animations" / (slot + ".bin")).read_bytes(), 26)
            cls.clips[slot] = np.stack([pose(tracks, joints, t)[0]
                                         for t in range(tracks[0].duration + 1)])
        cls.model = (PACKAGE / "character.bin").read_bytes()
        cls.ids = {k: int(v, 16) for k, v in re.findall(
            r"constant (\w+)\(0x([0-9a-fA-F]+)\)", (PACKAGE / "model_data.asm").read_text())}

        desc = profile["descriptor"]
        cls.helmet = target(cls.model, desc["high_offset"] + desc["stride_bytes"] * cls.joint["head"] + 4)
        cls.ball = target(cls.model, cls.ids["HELD_FOOTBALL_DISPLAY"] + 12)

    def vertices(self, start):
        points = []
        for i in range(start, len(self.model), 8):
            cmd = struct.unpack_from(">I", self.model, i)[0]
            if cmd >> 24 == 0xDF:
                self.assertTrue(points)
                return np.asarray(points)
            if cmd >> 24 == 1:
                vertex = target(self.model, i+4)
                for j in range((cmd >> 12) & 255):
                    points.append(struct.unpack_from(">3h", self.model, vertex + 16*j))
        self.fail("Unterminated display list")

    def test_smashes_reset_and_keep_moving_during_contact(self):
        for slot in (*FORWARD, "USMASH", "DSMASH"):
            first, stop = (13, 21) if slot == "USMASH" else (14, 24) if slot == "DSMASH" else (16, 23)
            pos = self.clips[slot][:, :, :3, 3]
            with self.subTest(slot=slot):
                for t in (0, -1):
                    np.testing.assert_allclose(pos[t], self.clips["IDLE"][0, :, :3, 3], atol=2)
                steps = np.linalg.norm(np.diff(pos[first:stop], axis=0), axis=2)
                self.assertTrue(np.all(steps.max(axis=1) > 1))

    def test_five_drive_angles_land_over_the_planted_boot(self):
        heights = []
        for slot in FORWARD:
            world = self.clips[slot]
            boot = world[13:23, self.joint["foot.L"], :3, 3]
            self.assertLess(np.ptp(boot, axis=0).max(), 6, slot)
            self.assertLess(boot[:, 1].max(), 32, slot)
            glove = world[16:23, self.joint["hand.R"], :3, 3]
            self.assertGreater(glove[:, 2].max(), 385, slot)
            heights.append(glove[1, 1])
        self.assertTrue(np.all(np.diff(heights) > 45))

    def test_swat_and_sweep_peak_during_hit_windows(self):
        swat = self.clips["USMASH"][:, self.joint["hand.R"], 1, 3]
        self.assertIn(int(swat.argmax()), range(13, 21))
        self.assertGreater(swat.max(), 775)
        hand = self.clips["DSMASH"][14:24, self.joint["hand.R"], :3, 3]
        self.assertGreater(hand[0, 2], 270)
        self.assertLess(hand[-2:, 2].max(), -250)
        self.assertLess(hand[:, 1].max(), 165)

    def test_one_large_mesh_for_glove_and_centered_projectile(self):
        held = self.ids["HELD_FOOTBALL_DISPLAY"]
        air = self.ids["PROJECTILE_FOOTBALL_DISPLAY"]
        attributes = self.ids["FOOTBALL_PROJECTILE_ATTRIBUTES"]
        self.assertEqual(target(self.model, attributes), air)
        geometry = target(self.model, held + 12)
        self.assertEqual(target(self.model, air + 12), geometry)
        transform = target(self.model, air + 4)
        self.assertEqual(self.model[transform:transform+64], translation_matrix((-76, 0, -32)))
        points = self.vertices(geometry)
        # Original football measured 90 x 54 x 52 after native rounding.
        np.testing.assert_allclose(np.ptp(points, axis=0), [179, 110, 104], atol=2)
        stage = struct.unpack_from(">hhhh", self.model, attributes+0x1C)
        diameter = struct.unpack_from(">H", self.model, attributes+0x24)[0]
        self.assertEqual(stage, (94, 0, -94, 94))
        self.assertEqual(diameter, 188)

    def test_pass_clears_helmet_and_keeps_release_point(self):
        helmet = self.vertices(self.helmet)
        football = self.vertices(self.ball)
        for action in ("NSP_GROUND", "NSP_AIR"):
            w = self.clips[action]
            center = (w[:, self.joint["hand.R"]] @ [76, 0, 32, 1])[:, :3]
            # The head joint is at the base of the helmet. Check for a
            # separating plane between the two actual packed meshes instead.
            for tick in range(2, 12):
                head, hand = w[tick, self.joint["head"]], w[tick, self.joint["hand.R"]]
                h = helmet @ head[:3, :3].T + head[:3, 3]
                b = football @ hand[:3, :3].T + hand[:3, 3]
                axis = b.mean(axis=0) - h.mean(axis=0)
                axis /= np.linalg.norm(axis)
                self.assertGreater((b @ axis).min() - (h @ axis).max(), 0, (action, tick))
            # Release on tick 12. Native code flattens the lateral axis.
            np.testing.assert_allclose(center[12, 1:]*1.05, [400, 250], atol=4)


if __name__ == "__main__":
    unittest.main()
