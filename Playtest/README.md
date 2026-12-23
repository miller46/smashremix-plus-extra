# Jack’s playtest builds

[Two-player playtest card](../output/pdf/fighter-playtest-card.pdf) | [Fighter polish checklist](../docs/fighter-polish-checklist.md)

**December 22 · [R43 — Boris, full roster](EXTRA29-20261222R43-BORIS-SRAM96.z64)** · [Motion and name comparison](../artifacts/boris-r43-dec22/view.html) · [Changes and checks](../docs/boris-r43.md)

December 23 · R43 remains the daily pick. Mundo M07b and Achilles A10 are separate single-fighter tests.

**Avoid throws with Achilles, Dr. Mundo, Scorpion and Sub-Zero in R43.** Both directions can freeze the game. [The same bug](../docs/throw-audit.md) affects R42 and Mundo M06 and M07. Use [A10](../artifacts/achilles/redesign/throw-fix/A10/ssb64asm_extra.z64) for Achilles or [N56](../artifacts/n56/MK-COMBO-20261220-SRAM32.z64) for the ninjas to test throws with separate 32 KB saves.

On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**. R43 keeps the [R42](EXTRA29-20261219R42-NINJAS-SRAM96.z64) save layout.

Only Boris changed. His name now matches the roster lettering, his glasses are larger and he carries the gun higher. He has a longer idle, revised jumps and landings, and three downward slaps. **The torso twist and facing on character select remain open.**

**Quick match.** Compare Boris’s name with Blitz’s, then pick **Boris 0x50** against Kirby on Dream Land. Run, reverse, jump and tap A up close. Check whether the gun clears his knee and the slap reaches Kirby from both sides.

The ROM’s SHA-256 matches the [offline results](../artifacts/boris-r43-dec22/candidate/qualification.json). All 81 roster checks passed. The 155 Boris checks used both full and isolated builds. Project64 and N64 play are unverified.

**Boris’s December 11 throw crash remains open.** Boris passed the check for this particular bug in R6, R42 and R43. The original build, platform and direction are unknown.

## Dr. Mundo M07b · separate 32 KB SRAM save

[Play M07b](../artifacts/drmundo/aerials/M07b/ssb64asm_extra.z64) · [Compare with M06](../artifacts/drmundo/aerials/M07b/index.html) · [Half speed](../artifacts/drmundo/aerials/M07b/reel.gif) · [Air checks](../docs/drmundo-aerials.md) · [Ground attacks](../docs/drmundo-ground.md) · [Movement](../docs/drmundo-movement.md) · [Specials](../docs/drmundo-specials.md)

Pick **Dr. Mundo 0x4D** against Kirby on Dream Land. Jump into neutral A, turn away for a backhand and catch Kirby above a platform with up air. Compare a late forward chop with a fast-fall spike. Repeat with Z just before landing. **Use M07b for throws.** Grab twice and throw in opposite directions. The recursion fix passed offline. Project64 and N64 checks are open.

## Optional ninja test · separate 32 KB SRAM save

**December 20 · [Play N56 spear into uppercut](../artifacts/n56/MK-COMBO-20261220-SRAM32.z64)** · Scorpion **0x4D** vs. Sub-Zero **0x4E**. In [ten offline checks](../docs/mk-combo.md), P2 stayed stunned for 28 ticks after Scorpion could move again. As neutral B reels P2 in, flick up and tap A together. Have P2 mash jump. [Contact poses](../artifacts/n56/view/combo.png)

**Scorpion throw retest.** N52 and N53 reproduce the Achilles bug offline. [N54](../docs/mk-ring.md) removed the faulty callbacks for both ninjas. N56 passes the same check. Try both directions and grab again after release. The exact ROM for the original crash is unknown.

## Where work stands

The [four-player Tag Team loading and Hyrule Castle fixes](../docs/cu-fall-r38.md) still need hardware checks. Check whether Bomberman’s kicked bombs slow and explode too soon. His run reversals, throws and selection audio also await feedback.

<details>
<summary>Fighter checkpoints and next match checks</summary>

| Pass | Last checkpoint | Next stopping point |
| --- | --- | --- |
| Dr. Mundo | [M07b aerials and landings](../docs/drmundo-aerials.md) · [Next passes](../docs/drmundo-plan.md#the-rest-of-the-match). R43 **0x56** has the older version. | Check the spike, the first input after landing and both throws in M07b. |
| Achilles | [A10 throw repair](../artifacts/achilles/redesign/throw-fix/A10/ssb64asm_extra.z64) · [Cue preview](../artifacts/achilles/redesign/voice/A09/index.html) · [Name and poses](../artifacts/achilles/redesign/polish/index.html) · [Taunt and wins](../artifacts/achilles/redesign/fury/index.html) · [Throws](../artifacts/achilles/redesign/throws/index.html) · [Aerials](../artifacts/achilles/redesign/air/index.html) · [Ground](../artifacts/achilles/redesign/ground/index.html) · [Specials](../artifacts/achilles/redesign/specials/index.html). Achilles alone, **0x4D**, separate 32 KB save. R43 keeps the original. | **[A09 crashed on back throw](../docs/achilles-throw-crash.md).** Fresh boot A10. In Training Mode at Hyrule Castle, face left, grab Jigglypuff, flick right. Try a forward throw and grab again. No confirmed live fallback yet. |
| Boris | R43 updates the name, glasses and 15 animations. | Confirm the label and close jab against Kirby. The selection turn, throws, point-blank Up A and HUD emblem still need work. |
| Scorpion | N56 extends the opening after a spear pull. | Delay the uppercut slightly, then try a second spear at close range. |
| Sub-Zero | N55 added the two-handed ice ball, rising ice uppercut and a longer ground slide. | In N56, try Up B during a fall. Check the low slide from just outside the old range and try to punish a miss. |
| Bomberman | R29 expands all 15 normal attacks and grab, and adds a new stock icon. | Try running A, forward and back air, a close grab and a long grab against shield. Check both throws and the new icon after a KO. |
| Cú Chulainn | R38 adds a descending guard and a distinct Up B fall and landing. | Check both descents and the first step after landing. R37 rapid A and up tilt feedback is still welcome. |
| Jack Skellington | R34 revises 19 movement clips, including both falls and the running turn. | Check a quick reversal, abrupt stop, long fall, air Up B and both landings. R33 eye and interruption checks remain open. [Notes](../docs/skellington-r34.md) |

[Stages for the rest of the roster](../docs/character-finishing-status-20261211.md) · [Playtest priorities](../CHARACTER_PRIORITIES.md)

</details>

<details>
<summary>Earlier ninja tests and comparisons · 32 KB SRAM</summary>

### Shared Mortal Kombat attacks

**December 20 · [Play N55 specials](../artifacts/n55/MK-ELEMENTS-20261220-SRAM32.z64)** · Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM**. Have P2 mash jump through a spear while P1 taps A on the reel-in. Swap roles. Try the ice ball, slide from farther out and use Up B after falling below the ledge. [Watch N54 and N55](../artifacts/n55/view/attacks.gif) · [Move notes](../docs/mk-elements.md)

**December 20 · [N54 throws and introductions](../artifacts/n54/MK-RING-20261220-SRAM32.z64)** · Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** and a save separate from R42. Confirm each fighter and listen for the name. Start with Scorpion, grab and hold, then throw each way. Miss, taunt, swap fighters and repeat. [Compare](../artifacts/n54/view/index.html) · [Watch](../artifacts/n54/view/attacks.gif) · [Notes](../docs/mk-ring.md)

**Crash reported after the N53 handoff.** Scorpion crashed during a throw. The exact file and platform are unconfirmed.

**December 19 · [N53 landings, falls and Sub-Zero’s run](../artifacts/n53/MK-FLOW-20261219-SRAM32.z64)** · Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** with a save separate from R42. Land with the Up Air boot still high, then repeat as it retracts. Try all five aerials on both fighters. Compare the run into a knee and the drop after Up B. [Watch](../artifacts/n53/view/attacks.gif) · [Compare with N52](../artifacts/n53/view/index.html) · [Notes](../docs/mk-flow.md)

**December 19 · [Back Air and Down Air ROM](../artifacts/n52/MK-REAR-AIR-20261219-SRAM32.z64)** · Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** with a save separate from R42. Jump past the other player and kick back. Try the hammer fist just before touching down and repeat with a Z-cancel. [Full speed](../artifacts/n52/view/attacks.gif) · [Compare with N51](../artifacts/n52/view/index.html) · [Move notes](../docs/mk-rear-air.md)

**December 19 · [Tilts and dash knee ROM](../artifacts/n51/MK-TILTS-20261219-SRAM32.z64)** · Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** with a save separate from R42. Try the three standing kicks, elbow and low poke. Dash into a knee, then miss and turn around. [Full speed](../artifacts/n51/view/attacks.gif) · [Compare with N50](../artifacts/n51/view/index.html) · [Move notes](../docs/mk-tilts.md)

**December 19 · [Jump attack test ROM](../artifacts/n50/MK-AERIALS-20261219-SRAM32.z64)** · Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** with a separate save from R42. Double jump backward, then try Forward Air mid-tuck. Check Neutral Air on a short hop and Up Air under a platform. [Full speed](../artifacts/n50/view/attacks.gif) · [Compare N49 and N50](../artifacts/n50/view/index.html) · [Plan and checks](../docs/mk-air-plan.md)

**December 19 · [High punch and uppercut ROM](../artifacts/n49/MK-PUNCHES-20261219-SRAM32.z64)** · Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** and a separate save. Hold A, release on either hand, then compare quick and charged Up Smashes. [Full speed](../artifacts/n49/view/attacks.gif) · [Compare with the last build in silhouette](../artifacts/n49/view/index.html) · [Test notes](../docs/mk-punches.md)

**December 19 · [Two-player attack test ROM](../artifacts/n48/MK-ATTACKS-20261219-SRAM32.z64)** · Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** with a separate save. Tap A, hold A and release. Try the Up Smash uppercut, Down Smash sweep from both sides and Forward Smash roundhouse. [Full speed](../artifacts/n48/view/attacks.gif) · [Compare and scrub](../artifacts/n48/view/index.html) · [Test notes](../docs/mk-attacks.md)

### Separate Scorpion tests

**December 19 · [Scorpion guard and descent test ROM](../artifacts/n47/SCORPION-GUARD-20261219-SRAM32.z64)** · Pick **Scorpion 0x4D**. Use **32 KB SRAM** and a separate save from R42. Walk slowly, speed up, release to idle and repeat facing the other way. Jump, double jump and use Up B above a platform. [Compare the motion](../artifacts/n47/view/index.html) · [Test notes](../docs/scorpion-guard.md)

**December 19 · [Scorpion sprint test ROM](../artifacts/n46/SCORPION-SPRINT-20261219-SRAM32.z64)** · This build adds only **Scorpion 0x4D** to the base roster. Use **32 KB SRAM** and a separate save from R42. Run several strides each way, reverse and try running A. Watch the tighter arm swing and lower knees. [Compare the runs](../artifacts/n46/view/index.html) · [Test notes](../docs/scorpion-sprint.md)

[Sub-Zero’s offline body study](../docs/ninja-body-study.md)

Earlier 32 KB comparisons · [Phase 2 ROM](../artifacts/n45/SCORPION-PHASE2-20261219-SRAM32.z64) · [Motion](../artifacts/n45/view/index.html) · [Phase 2 notes](../docs/scorpion-phase-two.md) · [Phase 1 ROM](../artifacts/n44/SCORPION-PHASE1-20261219-SRAM32.z64) · [Poses](../artifacts/n44/view/index.html) · [Phase 1 notes](../docs/scorpion-phase-one.md)

</details>

<details>
<summary>Earlier full-roster builds and crash reports</summary>

- [R42](EXTRA29-20261219R42-NINJAS-SRAM96.z64) changed both ninjas’ hips and guards. The hood gap and angular hip crease remain open. [Notes](../docs/ninjas-r42.md) · [Offline results](../artifacts/n42/candidate/qualification.json) · [Before and after](../artifacts/n42/view/before-after.png) · [Rotate or hide the arms](../artifacts/n42/view/index.html) · [Hip profile](../artifacts/n42/view/profile.png)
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

</details>
