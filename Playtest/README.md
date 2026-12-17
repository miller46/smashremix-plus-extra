# Jack’s playtest builds

[Two-player playtest card](../output/pdf/fighter-playtest-card.pdf) | [Fighter polish checklist](../docs/fighter-polish-checklist.md)

**December 16 · Play [R23 — Bomberman](EXTRA29-20261216R23-BOMBERMAN-SRAM96.z64).** Pick **Bomberman 0x4F**. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**.

**Try both sides.** Let him stand for four seconds. Look for the blink, glance and double glove tap. Run, reverse direction, jump and land. Watch the pink ball settle. Smash, take a hit and check that his face resets.

[Compare R22 and R23](../artifacts/bomberman/r23-review/playtest/comparison.html) · [Test notes](../docs/bomberman-arena-20261216.md) · [Offline checks](../artifacts/bomberman-r23-playtest/candidate/qualification.json)

## Where work stands

Bomberman’s kicked bombs still need a check for slowing down and exploding too soon. Run reversals, throws, select audio and Hyrule Castle visuals also await feedback on this build.

| Pass | Last checkpoint | Next stopping point |
| --- | --- | --- |
| Scorpion | Jack still sees missing legs and a broken-looking body. | Compare the head, shins and boots on select and in a match before further move polish. |
| Sub-Zero | Jack reports the same problem. Two isolated poses show legs offline. The reported failure is open. | Find the failing screen, costume or pose and compare it with the corrected build. |
| Bomberman | R23 rounds the model and adds a glance, glove taps, expressions and antenna bounce. | Look at him facing each way, then check a run reversal and landing next to a second player. |
| Cú Chulainn | R19 replaces R18’s spear throw with a thrust and adds a rising recovery and a two-horse chariot with new shading. | Compare the tip and shaft against short and tall opponents, then check recovery and dismounts. |

[Stages for the rest of the roster](../docs/character-finishing-status-20261211.md) · [Playtest priorities](../CHARACTER_PRIORITIES.md)

## Earlier builds

- [R19](EXTRA29-20261216R19-CU-SPECIALS-SRAM96.z64) introduced the charged thrust, rising spear and updated chariot. [Move sheet](../artifacts/cu-r19/review/R19-Specials.png) · [R19 notes](../docs/cu-specials-r19.md)
- [R18](EXTRA29-20261216R18-CU-CHULAINN-SRAM96.z64) introduced Cú’s new body and guard and still uses the spear throw. [Model comparison](../artifacts/cu-r18/review/C%C3%BA%20Chulainn%20-%20R17%20and%20R18.png) · [Idle](../artifacts/cu-r18/review/IDLE.gif) · [R18 notes](../docs/cu-ulster-r18.md)
- [R17](EXTRA29-20261216R17-BOMBERMAN-SRAM96.z64) introduced Bomberman’s wider rising punch, new name call, glossy bombs and win/loss animations. [Motion comparison](../artifacts/bomberman/r17-review/v1/comparison.html) · [Name call](../artifacts/bomberman/r17-call/announcer-decoded.wav) · [Bomb comparison](../artifacts/bomberman/r17-review/v1/bomb.png) · [R17 notes](../docs/bomberman-results-and-up-air-20261216.md)
- [R16](EXTRA29-20261216R16-BOMBERMAN-SRAM96.z64) changed Bomberman’s [reach and throws](../docs/bomberman-reach-and-throws-20261216.md).

**Older crash reports.** Bomberman can crash R9 when reversing a run and R7 when stopping. R11 passed the reversal test. The archived December 7 v10 can overflow on character select. [Reversal and allocation checks](../docs/bomberman-stage-clear-20261215.md) · [R7 crash and R8 repair](../docs/bomberman-followup-20261213.md)
