# Bomberman R16

Select **Bomberman 0x4F**. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**. [R16 playtest](../Playtest/EXTRA29-20261216R16-BOMBERMAN-SRAM96.z64) · [R15 comparison](../Playtest/EXTRA29-20261216R15-BOMBERMAN-SRAM96.z64)

The [interactive attack viewer](../artifacts/bomberman/r16-review/v3/reach.html) places the compiled hitbox over each frame of the R15 and R16 attacks. Try frame 21 of neutral air or frame 25 of down smash. The orange circle appears while that move can hit.

## Falling attacks

The neutral kick stays out as Bomberman drops. His other boot trails underneath him and his gloves counterbalance the leg. Down air starts with a tuck, then holds one boot below him while he looks down. Each has a single continuous hit window. Both still lead to a 12-tick landing at normal speed.

| Move | Active frames in R15 | Active frames in R16 | Maximum reach in game units, R15 → R16 |
| --- | --- | --- | --- |
| [Neutral air](../artifacts/bomberman/r16-review/v3/NAIR.gif) | 9–13 | 9–28 | 133 → 168 forward |
| [Down air](../artifacts/bomberman/r16-review/v3/DAIR.gif) | 13–17 | 13–28 | 52 → 119 below the fighter origin |

## Ground attacks

| Move | Change in the animation | Maximum reach in game units, R15 → R16 |
| --- | --- | --- |
| [Jab 1](../artifacts/bomberman/r16-review/v3/JAB1.gif), [2](../artifacts/bomberman/r16-review/v3/JAB2.gif), [3](../artifacts/bomberman/r16-review/v3/JAB3.gif) | Bomberman alternates shoulders, leans into each glove and reaches farther on the finish. | 193 → 231, 193 → 228, 207 → 250 forward |
| [Up tilt](../artifacts/bomberman/r16-review/v3/UTILT.gif) | A low windup leads to a rising glove beside his helmet. | 185 → 322 above the ground |
| [Down tilt](../artifacts/bomberman/r16-review/v3/DTILT.gif) | He drops onto his back leg, sweeps the front boot along the floor and folds back into his duck. | 67 → 206 forward |
| [Forward smash](../artifacts/bomberman/r16-review/v3/FSMASH.gif) | The lunge carries him 157 → 291 units. | 319 → 485 forward from the starting position |
| [Up smash](../artifacts/bomberman/r16-review/v3/USMASH.gif) | He springs higher and brings the helmet down farther in front. | 340 → 394 high and 146 → 211 forward |
| [Down smash](../artifacts/bomberman/r16-review/v3/DSMASH.gif) | His boot stretches out as he sweeps through both sides. | 144 → 205 forward and 136 → 196 backward |

Distances measure the outer edge of the attack using the compiled animation, fighter scale and active hitboxes. Damage and launch values match R15. The three jabs now aim lower to catch short opponents.

The offline test started the fighters side by side, then increased the gap in steps of five game units. Up tilt now reaches an idle Bomberman across a gap of 150 units, up from 30. Up smash reaches across 135 units, up from 70. Down smash covers an 80-unit gap in front and 75 behind, up from 20 and 15. At point-blank range, R15 down tilt missed Bomberman’s hurtboxes on every active frame. R16 reaches them on all six. These measurements exclude movement and hit reactions. [Compiled contact measurements and landing checks](../artifacts/bomberman-r16-20261216/candidate/native-File-delta.json)

## Grabbing and throwing

R15 placed the held fighter behind Bomberman. The new catch brings both hands up around the opponent and turns them to face him. In the forward throw, Bomberman dips before pushing outward. In the back throw, he spins through the release and finishes the turn on his recovery step. [Grab](../artifacts/bomberman/r16-review/v3/Grab.gif) · [Hold](../artifacts/bomberman/r16-review/v3/Hold.gif) · [Forward throw](../artifacts/bomberman/r16-review/v3/ThrowF.gif) · [Back throw](../artifacts/bomberman/r16-review/v3/ThrowB.gif)

The paired ROM test followed Donkey Kong from grab collision through release and separation in both directions. He stayed in front of Bomberman through all three hold samples. At the start of forward throw, his body dropped 28 game units, down from 177 in R15. Forward throw released on frame 14 for 7 damage. Back throw released on frame 17 for 8.

The [side view of the hold](../artifacts/bomberman/r16-hold/native/held-side.png) shows Bomberman gripping DK at the tie. Both glove silhouettes overlap DK during the hold. Neither did in R15. The [forward throw](../artifacts/bomberman/r16-hold/native/forward.gif) and [back throw](../artifacts/bomberman/r16-hold/native/backward.gif) replay the two fighters’ measured poses in slow motion until just before release. DK’s feet dip below Bomberman’s boots during the forward windup. The hands briefly separate from DK at the start of the back throw, then reconnect as he turns. DK’s legs obscure Bomberman for part of the spin. Check those moments at match speed. [Glove distances and visibility](../artifacts/bomberman/r16-hold/native/measurements.json) · [Native two-fighter trace](../artifacts/bomberman-r16-20261216/candidate/paired-throws/summary.json)

The [three-opponent comparison](../artifacts/bomberman/r16-hold/v3/held-side.png) projects the attachment onto DK, Kirby and another Bomberman. The helmets touch in the mirror matchup. Kirby and the mirror still need a live check.

## Review and playtest

The fixed-camera review compared all 14 revised motions with R15. The extended leg stays readable through the falling kicks and the gloves clear the helmet during the close-range punches. The saved rig reopened with 116 actions, replayed 39 clips and reproduced all 291 package files. The 29-character expansion passed boot, 126-fighter motion sizing, 23 bomb callback checks and all 79 roster regressions. Other moves retain their prior reviews. [Matched replay](../artifacts/bomberman/r16-public-replay-v3/export.json) · [R16 qualification](../artifacts/bomberman-r16-20261216/candidate/qualification.json) · [R15 notes](bomberman-aerials-and-crouch-20261216.md)

Try neutral air early in a jump and down air as you descend. Try the low sweep and up smash beside a short fighter, and throw a light and heavy fighter each way. Live collision feel, camera presentation and play on emulator or hardware remain open.

ROM SHA-256 `a1d528c3645e53a73298ebecc5aba092603b36ff7620c5006eb815f637e14707`.
