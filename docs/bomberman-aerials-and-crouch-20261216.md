# Bomberman R15

Pick Bomberman **0x4F** in the 29-fighter expansion. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**. [Play R15](../Playtest/EXTRA29-20261216R15-BOMBERMAN-SRAM96.z64) · [Play the approved R14](../Playtest/EXTRA29-20261216R14-BOMBERMAN-SRAM96.z64)

## Aerials

| Aerial | What to look for | Active frames | Same-scale comparison |
| --- | --- | --- | --- |
| Neutral | Scissor kick. One boot snaps out while the other folds underneath. | 9–13 | [R14 and R15](../artifacts/bomberman/r15-review/v2/NAIR.gif) |
| Forward | Bomberman pulls his glove back and steps into the punch in midair. | 12–16 | [R14 and R15](../artifacts/bomberman/r15-review/v2/FAIR.gif) |
| Back | A glance over his shoulder leads into a heel kick behind him. | 10–14 | [R14 and R15](../artifacts/bomberman/r15-review/v2/BAIR.gif) |
| Up | Bomberman tips his helmet aside and punches upward with his feet tucked. | 10–14 | [R14 and R15](../artifacts/bomberman/r15-review/v2/UAIR.gif) |
| Down | Both knees gather before one boot stamps down. | 13–17 | [R14 and R15](../artifacts/bomberman/r15-review/v2/DAIR.gif) |

The two punches now hit and sound like Bomberman’s glove. The three kicks use the striking boot. Each move still has its R14 damage, knockback, hit radius, active frames and landing timing. On an uninterrupted move his feet settle back into the rhythm of his fall.

## Crouch

Holding down now folds his knees, lowers his hips and tips his helmet over his gloves. In the fixed-camera side view, the top of his silhouette drops 11 pixels from idle, compared with 1 in R14. The controller trace measured the top of the helmet itself dropping 67.0 game units at the median held pose, up from 4.0. His boots stay planted as he breathes and rises. [Crouch entrance, hold and release](../artifacts/bomberman/r15-review/v2/CROUCH.gif)

## Playtest and verification

With a second fighter, try forward air just outside jab range, up air under a platform and back air after jumping past them. Hold down through a breath, then release while watching his boots. Match feel and live emulator or hardware presentation await Jack’s R15 playtest.

The artistic comparison covered five aerials and all three crouch states at match scale from two angles. The uppercut glove clears the top of the helmet and antenna by 5–7 pixels side-on. From the front the helmet partly hides his forearm. [Full motion comparisons](../artifacts/bomberman/r15-review/v2/review.md) · [Visual measurements](../artifacts/bomberman/r15-review/v2/visual-verdict.md)

The ROM controller check exercised every attack facing both ways, measured its contact against the visible limb and followed each attack back to idle. It drove crouch through entry, a full held loop and release. A fresh export reopened 107 actions, replayed 33 clips and reproduced the 291-file source package. R15 passed all 79 roster checks. R14’s bomb appearance and floor comparisons apply to the byte-identical item carried into R15. Other move families retain their earlier artistic reviews. [ROM qualification](../artifacts/bomberman-r15-20261216/candidate/qualification.json) · [Controller trace](../artifacts/bomberman-r15-20261216/candidate/R15-aerial-crouch/actor.json) · [Compiled changes since R14](../artifacts/bomberman-r15-20261216/candidate/native-File-delta.json) · [Matched export](../artifacts/bomberman/r15-public-replay-v2/export.json) · [R14 review](bomberman-run-jet-and-bombs-20261216.md)

ROM SHA-256 `8bc0689d9119728b090968c0819cf4af9d2402abd4b2983e7716f9171ef41140`.
