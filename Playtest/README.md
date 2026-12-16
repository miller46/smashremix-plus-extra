# Jack’s playtest builds

**December 16 · Play [R15 — Bomberman](EXTRA29-20261216R15-BOMBERMAN-SRAM96.z64).** Pick **Bomberman 0x4F**. On EverDrive-64 PRO, use **SRAM96** and **Start Game / STD**.

1. Punch forward in the air, then try the uppercut on a fighter above you. Watch which glove connects.
2. Jump past a second fighter and back-kick them. Try the neutral scissor kick and the downward stomp on the way down.
3. Hold down through a breath, then release. Watch how far his helmet drops and how his boots stay planted.

[Uppercut comparison](../artifacts/bomberman/r15-review/v2/UAIR.gif) · [Crouch comparison](../artifacts/bomberman/r15-review/v2/CROUCH.gif) · [All five moves and verification](../docs/bomberman-aerials-and-crouch-20261216.md).

R15 passed the raw controller checks in both directions and all 79 roster tests. Jack approved R14’s tilted bomb, running attack, jetpack recovery and smashes. [R14 comparison ROM](EXTRA29-20261216R14-BOMBERMAN-SRAM96.z64) · [R14 build notes](../docs/bomberman-run-jet-and-bombs-20261216.md). R15 SHA-256 `8bc0689d9119728b090968c0819cf4af9d2402abd4b2983e7716f9171ef41140`.

The archived December 7 Bomberman v10 can overflow on entering character select. [Allocation report](../docs/bomberman-stage-clear-20261215.md#december-7-v10-allocation-report)

[R9 movement comparison ROM](EXTRA29-20261214R9-BOMBERMAN-SRAM96.z64) · [R9 movement notes](../docs/bomberman-movement-20261214.md) · [R8 build notes](../docs/bomberman-followup-20261213.md). Cú Chulainn’s separate thrust work still needs its strongest hit lined up with the spearhead.

## Where work stands

Jack's earlier report that kicked bombs slow and detonate too soon remains open. Live run/stop stability, throws, select audio and Castle visuals also await named-build feedback. [Full feedback and move ideas](../CHARACTER_PRIORITIES.md)

| Pass | Last checkpoint | Next stopping point |
| --- | --- | --- |
| Scorpion | Jack still sees missing legs and a broken-looking body. R8 retains the previous roster model. | Compare the head, shins and boots on select and in a match before further move polish. |
| Sub-Zero | Jack reports the same problem. Two isolated poses show legs offline. The reported failure is open. | Find the failing screen, costume or pose and compare it with the corrected build. |
| Bomberman | R15 revises all five aerials and gives him a deeper held crouch. | Try the aerials against another fighter and watch the duck and rise in a match. |
| Cú Chulainn | R9 still has the spear throw at **0x54**. The recovered melee thrust puts its strong hit behind Cú while the blade points forward. | Fit the hit to the blade, then try a tap at maximum reach and punish a missed full thrust. [Recovery and comparison](../docs/cu-chulainn-r9-recovery-20261214.md) |

[Stages for the rest of the roster](../docs/character-finishing-status-20261211.md) · [Playtest priorities](../CHARACTER_PRIORITIES.md)

This folder keeps each published ROM under its own filename. Come back when you have time. The daily check carries the current pick forward while the next one is still in development.
