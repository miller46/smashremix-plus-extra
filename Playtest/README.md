# Jack’s playtest builds

[Two-player playtest card](../output/pdf/fighter-playtest-card.pdf) | [Fighter polish checklist](../docs/fighter-polish-checklist.md)

**December 16 · Play [R17 — Bomberman](EXTRA29-20261216R17-BOMBERMAN-SRAM96.z64).** Pick **Bomberman 0x4F**. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**.

1. Listen for “Bomberman!” when you select him. Jump under a second fighter and try the rising punch early and late.
2. Place a Down B bomb on the floor and throw one. Check the glossy shell, short fuse and floor contact.
3. Finish a match each way. Listen for the call over the music, and watch for the victory jump or stage-clear dance on a win and applause on a loss.

[Compare R16 and R17](../artifacts/bomberman/r17-review/v1/comparison.html) · [New name call](../artifacts/bomberman/r17-call/announcer-decoded.wav) · [Bomb comparison](../artifacts/bomberman/r17-review/v1/bomb.png) · [Checks and notes](../docs/bomberman-results-and-up-air-20261216.md)

All 79 roster tests passed offline. [R16 comparison ROM](EXTRA29-20261216R16-BOMBERMAN-SRAM96.z64) · [R16 reach and throws](../docs/bomberman-reach-and-throws-20261216.md). R17 SHA-256 `c5c2c882aec642c6d4ad2e46962c8085b1a4471910d3ca597516f8197e96a6c8`.

The archived December 7 Bomberman v10 can overflow on entering character select. [Allocation report](../docs/bomberman-stage-clear-20261215.md#december-7-v10-allocation-report)

[R9 movement comparison ROM](EXTRA29-20261214R9-BOMBERMAN-SRAM96.z64) · [R9 movement notes](../docs/bomberman-movement-20261214.md) · [R8 build notes](../docs/bomberman-followup-20261213.md). Cú Chulainn’s separate thrust work still needs its strongest hit lined up with the spearhead.

## Where work stands

Jack's earlier report that kicked bombs slow and detonate too soon remains open. Live run/stop stability, throws, select audio and Castle visuals also await named-build feedback. [Full feedback and move ideas](../CHARACTER_PRIORITIES.md)

| Pass | Last checkpoint | Next stopping point |
| --- | --- | --- |
| Scorpion | Jack still sees missing legs and a broken-looking body. R8 retains the previous roster model. | Compare the head, shins and boots on select and in a match before further move polish. |
| Sub-Zero | Jack reports the same problem. Two isolated poses show legs offline. The reported failure is open. | Find the failing screen, costume or pose and compare it with the corrected build. |
| Bomberman | R17 widens up air and updates bombs, the name call and results. | Try an overhead punch and play through a win and a loss. |
| Cú Chulainn | R9 still has the spear throw at **0x54**. The recovered melee thrust puts its strong hit behind Cú while the blade points forward. | Fit the hit to the blade, then try a tap at maximum reach and punish a missed full thrust. [Recovery and comparison](../docs/cu-chulainn-r9-recovery-20261214.md) |

[Stages for the rest of the roster](../docs/character-finishing-status-20261211.md) · [Playtest priorities](../CHARACTER_PRIORITIES.md)

This folder keeps each published ROM under its own filename. Come back when you have time. The daily check carries the current pick forward while the next one is still in development.
