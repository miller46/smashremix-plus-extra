# Jack’s playtest builds

[Two-player playtest card](../output/pdf/fighter-playtest-card.pdf) | [Fighter polish checklist](../docs/fighter-polish-checklist.md)

**December 19 · Play [R42 — full roster](EXTRA29-20261219R42-NINJAS-SRAM96.z64).** Pick **Scorpion 0x64** and **Sub-Zero 0x67**. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**. R41 and R42 share a save layout. Keep older saves separate.

R42 reshapes both fighters’ waists and upper legs and opens up their guards. It passed 81 roster tests and 22 focused checks offline. Jack still sees a gap under the hood and an angular hip crease. On Dream Land, swap sides, take one step and jab. Watch how each fighter settles back into guard.

[Before and after](../artifacts/n42/view/before-after.png) | [Rotate or hide the arms](../artifacts/n42/view/index.html) | [Check the hip profile](../artifacts/n42/view/profile.png) | [Notes and evidence](../docs/ninjas-r42.md)

## Separate Scorpion test

**December 19 · [Scorpion sprint test ROM](../artifacts/n46/SCORPION-SPRINT-20261219-SRAM32.z64)** · This build adds only **Scorpion 0x4D** to the base roster. Use **32 KB SRAM** and a separate save from R42. Run several strides each way, reverse and try running A. Watch the tighter arm swing and lower knees. [Compare the runs](../artifacts/n46/view/index.html) · [Test notes](../docs/scorpion-sprint.md)

R42 stays the full-roster pick while the new sprint awaits a match check. Sub-Zero’s [new body study](../docs/ninja-body-study.md) remains offline.

Earlier 32 KB comparisons · [Phase 2 ROM](../artifacts/n45/SCORPION-PHASE2-20261219-SRAM32.z64) · [Motion](../artifacts/n45/view/index.html) · [Phase 2 notes](../docs/scorpion-phase-two.md) · [Phase 1 ROM](../artifacts/n44/SCORPION-PHASE1-20261219-SRAM32.z64) · [Poses](../artifacts/n44/view/index.html) · [Phase 1 notes](../docs/scorpion-phase-one.md)

## Where work stands

The [four-player Tag Team loading and Hyrule Castle fixes](../docs/cu-fall-r38.md) still need hardware checks. Check whether Bomberman’s kicked bombs slow and explode too soon. His run reversals, throws and selection audio also await feedback.

| Pass | Last checkpoint | Next stopping point |
| --- | --- | --- |
| Scorpion | The sprint revision keeps the arms closer to the ribs and lowers the knees. | Hold a run, reverse and try running A. Check both directions. |
| Sub-Zero | R42 carries the same body fit into a slightly shorter guard. | Stand on both sides. Look at the back, wrists and elbows before and after a step. |
| Bomberman | R29 expands all 15 normal attacks and grab, and adds a new stock icon. | Try running A, forward and back air, a close grab and a long grab against shield. Check both throws and the new icon after a KO. |
| Cú Chulainn | R38 adds a descending guard and a distinct Up B fall and landing. | Check both descents and the first step after landing. R37 rapid A and up tilt feedback is still welcome. |
| Jack Skellington | R34 revises 19 movement clips, including both falls and the running turn. | Check a quick reversal, abrupt stop, long fall, air Up B and both landings. R33 eye and interruption checks remain open. [Notes](../docs/skellington-r34.md) |

[Stages for the rest of the roster](../docs/character-finishing-status-20261211.md) · [Playtest priorities](../CHARACTER_PRIORITIES.md)

## Earlier builds

- [R41](EXTRA29-20261219R41-NINJAS-SRAM96.z64) is the previous build for comparing idle silhouettes. [R41 notes](../docs/ninjas-r41.md)
- [R40](EXTRA29-20261219R40-NINJAS-SRAM96.z64) is the previous ninja build for comparing arms and posture. [R40 notes](../docs/ninjas-r40.md)
- [R39](EXTRA29-20261219R39-NINJAS-SRAM96.z64) establishes the ninja guards, forward knee guides and planted walk cycles. [R39 notes](../docs/ninjas-r39.md)
- [R38](EXTRA29-20261219R38-CU-TAG-CASTLE-SRAM96.z64) revises Cú’s falls, Tag Team allocations and Bomberman’s draw settings. [R38 notes](../docs/cu-fall-r38.md)
- [R37](EXTRA29-20261219R37-CU-RISING-SPEAR-SRAM96.z64) extended rapid A and added a rising spear up tilt. Jack reported four-player Tag Team and Hyrule Castle problems on hardware. [Notes](../docs/cu-rising-spear-r37.md)
- [R36](EXTRA29-20261219R36-CU-HERO-LIGHT-SRAM96.z64) introduced the human Ríastrad. Jack reported short bursts during continued A taps and a stiff up tilt. [Notes](../docs/cu-hero-light-r36.md)
- [R35](EXTRA29-20261218R35-CU-HOUND-SRAM96.z64) repaired the rapid-A crash path, increased neutral B launch and used a wolf form. [R35 notes](../docs/cu-hound-r35.md)
- [R34](EXTRA29-20261218R34-JACK-MOTION-SRAM96.z64) updated Jack Skellington’s movement. Repeated neutral A with Cú can crash R34. Use R42 to test it. [R34 notes](../docs/skellington-r34.md) · [Crash and repair](../docs/cu-hound-r35.md)
- [R33](EXTRA29-20261218R33-SKELLINGTON-SRAM96.z64) added Jack’s new look and idle. [R33 notes](../docs/skellington-r33.md)

- [R32](EXTRA29-20261218R32-CU-RIASTRAD-SRAM96.z64) added the Ríastrad and Irish roar. [R32 notes](../docs/cu-riastrad-r32.md)

- [R31](EXTRA29-20261218R31-CU-GAEILGE-SRAM96.z64) introduced the Irish calls and three victories. [R31 notes](../docs/cu-gaeilge-r31.md)
- [R30](EXTRA29-20261218R30-CU-SPEAR-SRAM96.z64) added the rapid jab and stronger charged spear. [R30 notes](../docs/cu-spear-r30.md)
- [R29](EXTRA29-20261217R29-BOMBERMAN-SRAM96.z64) widened Bomberman’s attacks and grab and added his stock icon. [R29 notes](../docs/bomberman-r29.md)
- [R28](EXTRA29-20261217R28-SCORPION-SRAM96.z64) lowered Scorpion’s spear and Flame Breath and changed Teleport Punch. [R28 notes](../docs/scorpion-r28.md)
- [R27](EXTRA29-20261217R27-CU-WATCH-SRAM96.z64) adds Cú Chulainn’s guard, spear salute and two-knock taunt. [R27 notes](../docs/cu-watch-r27.md)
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
