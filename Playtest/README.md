# Jack’s playtest builds

**December 16 · Play [R16 — Bomberman](EXTRA29-20261216R16-BOMBERMAN-SRAM96.z64).** Pick **Bomberman 0x4F**. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**.

1. Jump, start neutral A early, and fall onto the other fighter. Repeat with down air. The two kicks stay active for 20 and 16 frames.
2. Try the three jabs and both vertical tilts beside a short opponent. Check the longer forward smash from a step away, then try up and down smash at close range.
3. Grab a small fighter and a large one. Watch where the opponent sits between the gloves and how each throw releases.

[Compare all ten attacks frame by frame](../artifacts/bomberman/r16-review/v3/reach.html) · [Hold comparison](../artifacts/bomberman/r16-hold/native/held-side.png) · [All moves and verification](../docs/bomberman-reach-and-throws-20261216.md)

Jack approved R15’s aerials and crouch. R16 passed both Donkey Kong throw tests and all 79 roster tests offline. [R15 comparison ROM](EXTRA29-20261216R15-BOMBERMAN-SRAM96.z64) · [R15 aerials and crouch](../docs/bomberman-aerials-and-crouch-20261216.md). R16 SHA-256 `a1d528c3645e53a73298ebecc5aba092603b36ff7620c5006eb815f637e14707`.

The archived December 7 Bomberman v10 can overflow on entering character select. [Allocation report](../docs/bomberman-stage-clear-20261215.md#december-7-v10-allocation-report)

[R9 movement comparison ROM](EXTRA29-20261214R9-BOMBERMAN-SRAM96.z64) · [R9 movement notes](../docs/bomberman-movement-20261214.md) · [R8 build notes](../docs/bomberman-followup-20261213.md). Cú Chulainn’s separate thrust work still needs its strongest hit lined up with the spearhead.

## Where work stands

Jack's earlier report that kicked bombs slow and detonate too soon remains open. Live run/stop stability, throws, select audio and Castle visuals also await named-build feedback. [Full feedback and move ideas](../CHARACTER_PRIORITIES.md)

| Pass | Last checkpoint | Next stopping point |
| --- | --- | --- |
| Scorpion | Jack still sees missing legs and a broken-looking body. R8 retains the previous roster model. | Compare the head, shins and boots on select and in a match before further move polish. |
| Sub-Zero | Jack reports the same problem. Two isolated poses show legs offline. The reported failure is open. | Find the failing screen, costume or pose and compare it with the corrected build. |
| Bomberman | R16 extends the falling kicks and ground attacks and revises grabs and throws. | Try the three checks above in a two-player match. |
| Cú Chulainn | R9 still has the spear throw at **0x54**. The recovered melee thrust puts its strong hit behind Cú while the blade points forward. | Fit the hit to the blade, then try a tap at maximum reach and punish a missed full thrust. [Recovery and comparison](../docs/cu-chulainn-r9-recovery-20261214.md) |

[Stages for the rest of the roster](../docs/character-finishing-status-20261211.md) · [Playtest priorities](../CHARACTER_PRIORITIES.md)

This folder keeps each published ROM under its own filename. Come back when you have time. The daily check carries the current pick forward while the next one is still in development.
