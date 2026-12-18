# R26 · Scorpion and Sub-Zero

[Play the full roster](../Playtest/EXTRA29-20261217R26-NINJAS-SRAM96.z64) · [Compare the renders](../artifacts/n26/compare.html) · [Movement](../artifacts/n26/motions2/movement.gif) · [Pose sheet](../artifacts/n26/motions2/poses.png)

Pick **Scorpion 0x64** and **Sub-Zero 0x67**. Check the hoods, masks, belts, shins and boots before and after confirming. On Dream Land, run apart, turn, jump past each other, take a hit and respawn. Try an alternate color and a rematch. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**. The save layout matches [R25](../Playtest/EXTRA29-20261217R25-CU-FLIGHT-SRAM96.z64).

**Live result pending.** If the body still breaks, one shot of the first bad pose with the platform, color and facing will help isolate it. Both builds look intact in the ordinary offline captures.

## What changed

Tiny transparent corners in the MK4 textures put solid body surfaces through the same rendering path as cutouts. R26 draws the mask, hip, lower-leg and foot batches with constant opacity. Both models keep their original geometry, colors, textures, rigs, moves and animations. Each model changes by 39 bytes. All 8,372 other compiled resources match R25. [Resource comparison](../artifacts/n26/candidate/comparison.json)

| Offline check | Observation |
| --- | --- |
| Two fighters together on select | Four paired captures from each ROM, covering two draw contexts before and after requesting selection. Both heads and both sets of boots are visible. Matching views are pixel-identical. The capture bypasses cursor navigation and full menu animation. |
| Deliberate opacity loss | In a copy of the selected frame, clearing the opacity bits in nine textures per fighter reproduced the [missing parts on R25](../artifacts/n26/stress1/R25-alpha-off.png). It changed 982 pixels. [R26 stayed intact](../artifacts/n26/stress1/solid-alpha-off.png) with zero changed pixels. This establishes resistance to that failure. It cannot identify the trigger in Jack's match. |
| Model detail | All 741 triangles remain on each model at both detail levels. 27 triangle bounds touch the padding boundary, none cross into it. [Texture checks](../artifacts/n26/uv-bounds.json) |
| Dream Land | Swapping each compiled body into two archived Sub-Zero poses produced matching R25 and R26 pixels. These are material comparisons using the same pose and camera. They do not exercise a live two-player match. |

## Readability in motion

The preview now reads the animation flags from the ROM. Its first version mistook an extra movement track for a body joint in Scorpion's entrance and showed detached boots. I corrected the preview and checked the first shin and ankle positions in [all 119 animation files](../artifacts/n26/bind-check.json). The ROM itself already had the expected flags.

I reviewed samples of the entrance ending, idle, run, forward jump, light landing and first jab from the R26 packets. Both masks and shin guards read clearly from the front. Scorpion's legs bunch together on the run and Sub-Zero's boots line up in side-on idle. The narrow poses and stiff upper bodies still deserve an animation pass. The [offline study](../artifacts/n26/motions2/motion.json) leaves out stage travel, gameplay transitions, reactions, other attacks and results. Project64 and hardware checks remain open.

## Build record

The [material exporter](../scripts/ninja_body.py) uses the matched Blender exports and both installed fighter pipelines. [R26 checks](../artifacts/n26/candidate/qualification.json) cover the offline boot, 126 fighters, 81 regression and material checks, 23 Bomberman callback checks and the translation guard. The [repair plan](ninja-appearance-plan.md) predates R25. The comparisons use R25, the last release before this pass.

ROM SHA256 `c306acce03cddd98337b7822e1cff46cb9d0a631491e8aede50231755b863c01`.
