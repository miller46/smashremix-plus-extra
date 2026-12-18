# Cú Chulainn · R25 aerials

[Play R25](../Playtest/EXTRA29-20261217R25-CU-FLIGHT-SRAM96.z64) · [Normal speed](../artifacts/cu-r25/review/R25-Speed.gif) · [One-third speed](../artifacts/cu-r25/review/R25-Flight.gif) · [R24 comparison](../artifacts/cu-r25/review/R25-Comparison.png)

Pick **Cú Chulainn 0x54**. Bomberman stays **0x4F**. Use **SRAM96** and **Start Game / STD** on EverDrive-64 PRO. Keep the R24 save separate. The generated SRAM layout tag changed and the game refuses writes to a mismatched layout.

## First matchup

Jump over a standing opponent and press **down + A** early. Cú draws both knees up, braces the spear with his shield hand, then folds his weight over the point. Try to land on someone near the end of that extension. The outer blade spikes through frame 33. The inner shaft launches upward. Cú keeps his normal fall speed and air drift. This move adds no forced fast-fall, bounce or landing hit.

Try neutral A while drifting across an opponent. The front boot and trailing heel both count. Jump past them and swing back with the shield. Use forward A to catch a retreat or up A to intercept a jump. Land during each attack and try shielding immediately. Repeat against a short fighter.

| Input | First hit | Lingering hit | Active | Outer damage | Inside damage | Landing clip |
| --- | --- | --- | --- | --- | --- | --- |
| Neutral A · scissor kick | 4–9 | 10–23 | 20 frames | 10 → 7% | 8 → 5% | 10 frames |
| Forward A · descending thrust | 7–12 | 13–22 | 16 frames | 13 → 9% | 9 → 6% | 13 frames |
| Back A · shield bash | 6–11 | 12–20 | 15 frames | 14 → 10% | 10 → 7% | 12 frames |
| Up A · overhead sweep | 5–10 | 11–20 | 16 frames | 11 → 8% | 8 → 6% | 11 frames |
| Down A · spear drive | 10–17 | 18–33 | 24 frames | 15 → 10% | 10 → 7% | 17 frames |

Frames start at zero at 60 Hz. Damage is the base value before modifiers. A single continuous set of hitboxes follows the boots, shield or shaft. The native damage update reduces power in place so earlier contact still counts. Gold in the preview marks the first hit window and teal the lingering window. The playhead covers the longest animation. Each shorter move holds its final pose for comparison.

## Motion review

These previews decode R25 motion and model data offline. They omit the stage, world travel, hitstop, spark, camera and sound. The comparison holds the camera scale constant and shows both facings for R25.

| Group | Finding | Live question |
| --- | --- | --- |
| Neutral and back | The boots cover a wide split. On back air the head turns first and the shield center leads the folded arm. The shield detail reads best from its outer side. | Can a player cross through an opponent and still catch them? |
| Forward and up | The forward tip slopes lower through the hold. The upward point starts just ahead of the head and finishes behind it. | Can a falling target drift into the late hit? |
| Down | A high gather and a sharply bent torso separate the drive from the other thrusts. The point stays below the boots through the late hit. | Can the player place the spike without losing control of the fall? |
| Five landings | Both boots stay planted and the spear clears the floor on the decoded clips. The landing pose retains a small knee bend relative to idle. The largest surface difference at the join measures 0.76 pixels at comparison scale. | Do the abrupt switches from early or late contact to the planted poses feel natural? |

The initial transform check flagged the landing joins. The [scene replay](../artifacts/cu-r25/replay.json) retains those warnings and measures the visible model against idle. The ten new files re-exported identically. Locomotion, grounded attacks, specials, throws, reactions and select or victory acting did not receive another artistic pass. Live hardware and emulator results remain open.

## Compiled checks

- [Input](../artifacts/cu-r25/candidate/inputs.json) covers 10 no-item A selections with the angle math and status loader supplied by the test.
- [Contact and landing](../artifacts/cu-r25/candidate/aerial.json) covers 250 contact or miss cases. A fresh target at the same location was hit on every active tick of each move in both directions. 10 repeat checks held the same victim through the damage change. The 25 landing cases cover early, active and late landings, Z-cancel and staying airborne. These fixtures supply a synthetic hurtbox, joint poses and floor result to the native routines.
- [Frame progression](../artifacts/cu-r25/candidate/clock.json) follows each live move from its first hit through the end of landing lag eligibility. The native event clock changed each slot's power, cleared the attack and restored the late landing flag at the expected frames.
- [Full roster](../artifacts/cu-r25/candidate/qualification.json) covers the boot audit, 126 fighter allocations, 79 regressions and 23 Bomberman callbacks. All 29 R24 Cú clips, the ground attack commands and 2723 named animations for other fighters match R24. [Special moves](../artifacts/cu-r25/candidate/specials.json) and [Neutral B](../artifacts/cu-r25/candidate/contact.json) passed 14 checks and 184 contact cases.

Use the matched Blender scene and fighter under extra_characters/CuChulainn on codex/cu-chulainn-r25. The scripts/cu_chulainn/r25 recipes expect the local R24 workspace and release captures. From the repository root, use the shared heavy resource wrapper to run stage.py into a fresh artifact directory, build.py scoped candidate, then verify.py. For reauthoring, run bake.py then package.py between staging and assembly.

ROM SHA-256 `85e2767f5b3ca6eccb62e502424ca1e045b26930413ff4a0767da602e189d032`
