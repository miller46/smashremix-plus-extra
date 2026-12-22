# Shared Mortal Kombat tilts and dash attack · N51

[Two-fighter ROM](../artifacts/n51/MK-TILTS-20261219-SRAM32.z64) · [Full speed](../artifacts/n51/view/attacks.gif) · [Interactive comparison](../artifacts/n51/view/index.html) · [Silhouettes](../artifacts/n51/view/silhouette.png)

Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM**, with a separate save from the R42 full roster. This build continues [N50](mk-air-plan.md) and retains the new jump attacks and upright double jump.

## Try it in a match

- Face a second player on level ground. Angle Forward Tilt up and down, then compare the level kick. Walk back until only the boot connects and swap fighters.
- Try Up Tilt under a jumping opponent, then compare Up Smash. Check the shorter elbow arc against someone standing right next to you.
- Poke a crouching opponent with Down Tilt. Check how fast the leg comes back if you miss.
- Dash into the knee after a short start and a longer run. Try a shield, a miss and a ledge. Check whether the step out of the run or the landing catches your eye.

## Motion review

The [Scorpion](../artifacts/n51/view/Scorpion-compare.png) and [Sub-Zero](../artifacts/n51/view/SubZero-compare.png) comparisons alternate N50 and N51 at the same scale. The viewer can hide the costumes or mark the center of each active hit. It plays the exported poses in place. Both fighters use their own saved meshes, joint lengths, guards and hit windows.

| Action | Scorpion active ticks | Sub-Zero active ticks | Offline assessment |
| --- | --- | --- | --- |
| Forward Tilt with three angles | 10–13 | 10–14 | The knee chambers before the heel snaps to mask, rib or knee height. Scorpion leans back farther. Sub-Zero keeps a taller line and reaches farther. |
| Up Tilt | 8–12 | 11–15 | A short dip leads into an upward elbow. The fist folds back above the mask, leaving the long uppercut to Up Smash. Check the new close range. |
| Down Tilt | 10–13 | 9–13 | The front heel shoots out from a crouch while the rear leg supports the body. The kick stays low through contact and retracts before the fighter rises. |
| Dash Attack | 8–13 | 9–14 | The knee drives up as the trailing leg stretches behind. The opening matches one specific running pose per fighter. The knee and near forearm can overlap from the side. Check other run phases in a match. |

The 12 revised clips preserve duration, hit timing, damage and launch settings. The hit follows the actual elbow, front boot or knee. The dash replaces the two arm hitboxes with one knee hitbox and keeps the original 40-tick travel and ground callbacks. The small lift is part of the pose. N50’s other actions remain unchanged and were outside this visual pass.

Both saved scenes reproduced all revised clips. [Compiled tests](../artifacts/n51/Pair/commands.json) cover eight action routes per fighter including the intermediate stick angles, 456 contact samples in both directions at three sizes, a single victim record during each strike, and 492 samples of native dash travel. Bounds cover both ends of the elbow and knee joints and the full striking boots. Tests also checked dash completion, floor loss, jab handoffs, smashes and allocation limits across the 99 fighter slots. [Pose measurements](../artifacts/n51/view/review.json) record the active centers and transitions. Opponent reactions, shield contact, input feel, hitstop and stage movement remain for live Project64 or hardware playtesting.

The matched source is on `codex/mk-tilts` and in `artifacts/n51/workspace`. The ROM SHA-256 is `cec1e20443fb09b2e0f9ae2c868273c4eb73b1b4fc95c8c41596b2d73dcf5287`.
