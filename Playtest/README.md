# Jack’s playtest builds

[Two-player playtest card](../output/pdf/fighter-playtest-card.pdf) | [Fighter polish checklist](../docs/fighter-polish-checklist.md)

**December 17 · Play [R27 — Cú Chulainn](EXTRA29-20261217R27-CU-WATCH-SRAM96.z64).** Pick **Cú Chulainn 0x54**. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**. Use a separate save because the layout tag changed from R26.

**One short match.** Pick Cú against Scorpion. Pause before confirming to see Cú salute, then let him take two breaths and taunt. Listen for both shield knocks. Have Scorpion run, turn and land beside him so you can check his shins and boots.

**Checked offline.** R27 passed 81 regression tests and retained both R26 ninja models. The new guard, salute and taunt passed animation checks. The sound mix and the missing parts Jack saw in play still need a live check.

[Game speed](../artifacts/cu-r27/review/R27-Watch.gif) · [Half speed](../artifacts/cu-r27/review/R27-Slow.gif) · [R26 comparison](../artifacts/cu-r27/review/R27-Comparison.png) · [Notes](../docs/cu-watch-r27.md) · [Offline checks](../artifacts/cu-r27/candidate/qualification.json)

## Where work stands

Bomberman’s kicked bombs still need a check for slowing down and exploding too soon. Run reversals, throws, select audio and Hyrule Castle visuals also await feedback on this build.

| Pass | Last checkpoint | Next stopping point |
| --- | --- | --- |
| Scorpion | His hood, waist and boots stayed visible in the R26 opacity test. Work on his specials has started from R27. | Check his entrance and turn mid-run. His legs still overlap from the side in some poses. |
| Sub-Zero | R26 keeps the mask and legs intact in the same test. | Check both facings and an alternate color. Look for his boots on landing and after a respawn. |
| Bomberman | R23 rounds the model and adds a glance, glove taps, expressions and antenna bounce. | Look at him facing each way, then check a run reversal and landing next to a second player. |
| Cú Chulainn | R27 adds an alert guard, a spear salute on select and a double knock on the shield. | Check the transition from hover, then try the taunt in both directions. Watch the boots on slopes and listen for both knocks. |
| Jack Skellington | The R20 offline card passed 63 source/data and 53 compiled checks with no new fix identified. | Pick **0x65**. Try the slower movement, ground/air Up B and short/large-opponent contact. [12-row review](../docs/skellington-playtest-card-r20-20261216.md). |

[Stages for the rest of the roster](../docs/character-finishing-status-20261211.md) · [Playtest priorities](../CHARACTER_PRIORITIES.md)

## Earlier builds

- [R26](EXTRA29-20261217R26-NINJAS-SRAM96.z64) keeps Scorpion and Sub-Zero opaque through the visual test. [R26 notes](../docs/ninjas-r26.md)
- [R25](EXTRA29-20261217R25-CU-FLIGHT-SRAM96.z64) added Cú’s aerials and landing reactions. [R25 notes](../docs/cu-flight-r25.md)
- [R24](EXTRA29-20261217R24-CU-DUBAN-SRAM96.z64) added Cú’s standing A string, shield checks and smashes. [R24 notes](../docs/cu-duban-r24.md)
- [R23](EXTRA29-20261216R23-BOMBERMAN-SRAM96.z64) added Bomberman’s rounder model and facial acting. [R23 notes](../docs/bomberman-arena-20261216.md)
- [R22](EXTRA29-20261216R22-CU-CONTACT-SRAM96.z64) extended Cú’s Neutral B along the shaft for point-blank contact. [R22 notes](../docs/cu-contact-r22.md)
- [R21](EXTRA29-20261216R21-CU-CROSS-SRAM96.z64) added the tight guard and rear-foot pivot. [R21 notes](../docs/cu-cross-r21.md)
- [R20](EXTRA29-20261216R20-CU-FORD-SRAM96.z64) added the braid, rising backswing and changes to chariot starts on slopes and ledges. [R20 notes](../docs/cu-specials-r20.md)
- [R19](EXTRA29-20261216R19-CU-SPECIALS-SRAM96.z64) introduced the charged thrust, rising spear and updated chariot. [Move sheet](../artifacts/cu-r19/review/R19-Specials.png) · [R19 notes](../docs/cu-specials-r19.md)
- [R18](EXTRA29-20261216R18-CU-CHULAINN-SRAM96.z64) introduced Cú’s new body and guard and still uses the spear throw. [Model comparison](../artifacts/cu-r18/review/C%C3%BA%20Chulainn%20-%20R17%20and%20R18.png) · [Idle](../artifacts/cu-r18/review/IDLE.gif) · [R18 notes](../docs/cu-ulster-r18.md)
- [R17](EXTRA29-20261216R17-BOMBERMAN-SRAM96.z64) introduced Bomberman’s wider rising punch, new name call, glossy bombs and win/loss animations. [Motion comparison](../artifacts/bomberman/r17-review/v1/comparison.html) · [Name call](../artifacts/bomberman/r17-call/announcer-decoded.wav) · [Bomb comparison](../artifacts/bomberman/r17-review/v1/bomb.png) · [R17 notes](../docs/bomberman-results-and-up-air-20261216.md)
- [R16](EXTRA29-20261216R16-BOMBERMAN-SRAM96.z64) changed Bomberman’s [reach and throws](../docs/bomberman-reach-and-throws-20261216.md).

**Older crash reports.** Bomberman can crash R9 when reversing a run and R7 when stopping. R11 passed the reversal test. The archived December 7 v10 can overflow on character select. [Reversal and allocation checks](../docs/bomberman-stage-clear-20261215.md) · [R7 crash and R8 repair](../docs/bomberman-followup-20261213.md)
