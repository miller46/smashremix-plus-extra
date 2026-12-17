# Bomberman R23

[Play R23](../Playtest/EXTRA29-20261216R23-BOMBERMAN-SRAM96.z64) · [Compare R22 and R23](../artifacts/bomberman/r23-review/playtest/comparison.html) · [R22 control](../Playtest/EXTRA29-20261216R22-CU-CONTACT-SRAM96.z64) · [Offline checks](../artifacts/bomberman-r23-playtest/candidate/qualification.json)

Pick **Bomberman 0x4F**. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**. This full roster carries Cú’s R22 close-range spear at **0x54**.

## What to try

Stand still for four seconds on each side. He blinks, looks out and pats his gloves twice. Run toward the other player, brake and turn. Jump and land next to them. Look for the pink ball to lag behind his head and settle. Try a smash, take a hit and check that the face returns to normal.

[Five matching poses](../artifacts/bomberman/r23-review/playtest/lineup.png) · [Idle](../artifacts/bomberman/r23-review/playtest/IDLE.gif) · [Run](../artifacts/bomberman/r23-review/playtest/RUN.gif) · [Landing](../artifacts/bomberman/r23-review/playtest/LAND.gif) · [Expressions](../artifacts/bomberman/r23-review/playtest/faces.png)

## Appearance and motion

The supplied Hero model keeps its UVs, 25 joints and foot supports. A rounder helmet, lighter peach window, quieter outline and dark eyes give the face more room. The blue suit extends over the thighs. Taller rounded boots shorten the exposed legs while keeping the old leg reach. The gloves are 17% larger and their pink highlights are softer. The packed model and sprite banks keep their original sizes.

The 216-tick idle includes a five-tick blink and two hand contacts. Surprise turns to a wince and a blink on damage. Smashes close the eyes briefly before the determined face. The pink ball uses keyed follow-through on 12 movement clips. The empty neck carries the two offsets while a translation on its child keeps the helmet in place. The native sprite update sees the previous pose. Both draw callbacks use the current pose and restore the authored yaw so the gameplay skeleton is unchanged between draws.

## Review coverage

Compared the default color at the same scale across 602 paired time samples from **22 of 199** packed clips, including all 12 changed movement clips. The viewer uses one- or two-tick sampling with a front and side view, plus both facings for the camera turn. World travel, opponents, collisions and in-game lighting are outside this preview.

| Group | R23 artistic verdict and open check |
| --- | --- |
| Idle, walk, dash, run, brake, turn and run reversal | Acceptable offline. The face stays readable from the side. The glove taps read most clearly from the front. Check both directions at match distance. |
| Jump squat, jump, double jump, fall, land and crouch | Acceptable offline. The delayed rebound makes the landing less rigid. Check the fall into the first grounded pose with a controller. |
| Hurt, three smashes, up air and ground Up B | Acceptable offline. Look for the fast change of expression at startup. Contact, hit interruption and jet visibility need a live check. |
| Taunt, victory and loss | Acceptable offline. The lighter face makes the happy eyes legible. Check selection and results with the game camera. |
| Remaining 34 owned clips and 143 compatibility entries | Unreviewed visually in this pass. This includes two-person throws, other attacks, remaining specials and defensive, ledge and recovery states. |

The offline controller test covers a crouch and release, neutral into jumps and mirrored up airs through landing, and running reversals. The viewer plays clips individually. Live transition blending, controller feel, menu framing and the hardware draw remain open. Previously requested checks of kick speed and fuse duration, throw contact and announcer balance remain open.

## Evidence and source

- [Source and editable scene](../extra_characters/Bomberman/movement_source/) · [Replay receipt](../artifacts/bomberman/r23-replay-v4/export.json). Reopened 118 actions and exported 41 clips. All 292 local files match the build, including the optional local backup. Generated backups stay out of Git.
- [Native file comparison](../artifacts/bomberman-r23-playtest/candidate/native-File-delta.json). Of 8,357 native resources, 12 animations, the model and the accessory bank differ. Compiled gameplay commands and active hit centers match R22 for the full 15-attack set. Neutral and down aerial landing still use 12 ticks.
- [Foot contact](../artifacts/bomberman/r23-work/ground.json). Original bottom vertices match at both detail levels. Grounded extremes are -1.316 to 0.419 model units. At a 96-pixel helmet height the maximum deviation is 0.48 pixels. The motion writer allows 0.5 units of translation error per compressed track.
- [Native pose and up air](../artifacts/bomberman-r23-playtest/candidate/uppercut/actor.json) · [Reversal](../artifacts/bomberman-r23-playtest/candidate/reversal/actor.json). The controller trace samples 19 idle ticks on each side at both renderer entry points, with the renderer itself stubbed. The up-air hit is active on ticks 10 through 21.
- 26 fighter tests, 23 compiled callback checks and 79 roster checks passed. [Motion and menu allocation](../artifacts/bomberman-r23-playtest/candidate/motion-heap.json) covered 126 fighters. [Voice check](../artifacts/bomberman-r23-playtest/candidate/audio.json) confirms the compiled samples. These checks do not replace a live match.
- Rebuild from the frozen R22 roster with [the isolated builder](../scripts/build_bomberman_r23.py) under the shared heavy-resource lease. Use the [matched package](../extra_characters/Bomberman/) and a fresh output folder. The source for the appearance pass is [bm64_appearance.py](../scripts/bomberman/bm64_appearance.py) and [bm64_acting.py](../scripts/bomberman/bm64_acting.py).

ROM SHA-256 `03410765a088bea903223d591656e2f66ca3c2fea842174ddeb6844c67475e1b`.
