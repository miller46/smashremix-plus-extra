# Cú Chulainn · Dúban · R24

[Play the full roster](../Playtest/EXTRA29-20261217R24-CU-DUBAN-SRAM96.z64) · [Slow motion](../artifacts/cu-r24/review/R24-Duban.gif) · [R23 beside R24](../artifacts/cu-r24/review/R24-Comparison.png)

Pick **Cú Chulainn 0x54**. Bomberman is still **0x4F**. EverDrive-64 PRO uses **SRAM96** and **Start Game / STD**. Keep a separate R24 save. The generated save layout tag changed from R23 and the game refuses writes against a mismatched layout.

## Try the handoff

Start next to your opponent. Tap **A, A**. Cú checks them with his spear grip and rolls his shield up under them. Let the second hit finish, then commit to a direction. Press lightly forward with A to keep checking them with the shield. Flick the stick with A to go for the bigger hit. If charged smashes are on, try holding A through the windup.

| Read | Attack | Active frames | Fresh base damage |
| --- | --- | --- | --- |
| They crowd you | A, then A | 3–4, then 4–6 | 3%, then 4% |
| They stay close | Forward tilt | 7–9 | 8% shield, 6% inside |
| They stay in front | Forward smash | 13–16 | 17% shield, 13% inside |
| They jump or pop up | Up smash | 10–15 | 16% point, 12% shaft |
| They roll through | Down smash | 11–14 front, 21–24 back | 14% / 11% shield, 13% / 10% spear |

Each timing starts at the beginning of that attack. The first jab accepts the second at frame 8. The second ends the string. Finishing with a smash takes another timed input. Whether it connects depends on spacing, damage and what the opponent does. Try a short and a tall opponent at low and high damage. Check both sides, especially the gap before the rear spear. With charge enabled, Cú holds his windup on frame 8 for forward smash and frame 7 for up or down smash.

## What changed

The old hurley and its projectile reflector lived on all five forward-tilt inputs. Those inputs now select high, level or low quick shield checks. All five forward-smash inputs select heavier versions with a knee lift, a plant, a flash on the shield and a longer recovery. The shield checks and bash are attacks. They provide no new block, reflect or armor. The spear stays in hand and the old hurley display is inactive. The two new standing jabs replace the old rapid sequence. The upward tilt keeps its previous spear script.

The rising cut starts near the knee with the feet on the ground. The low attack uses the shield first, then winds around to put the point behind Cú. Neutral B keeps its magic and long reach. R23 Bomberman and the R22 close-contact spear fix carry forward.

## Review and evidence

R23 and R24 were compared offline at a common camera scale. The slow-motion clip plays the decoded poses at one-third speed. It joins the attacks at their animation boundaries without simulating an opponent, hitstop, charge holds, effects or input delay. The shield side shows the impact best. From the opposite side the long spear behind him and the front boot plant make the bash easier to distinguish from a check. The rear spear is a separate beat after the shield. Its timing against a real roll still needs a match.

- [Attack checks](../artifacts/cu-r24/candidate/combat.json) covered 384 contacts and misses per build across 14 action bindings, including both facings, close targets, overlap priority and repeat damage prevention. The tests used compiled commands, decoded poses, a synthetic victim and the native contact and damage routines. They also exercised the jab branch, disabled third and rapid jabs, and optional charge holds through release.
- [Specials](../artifacts/cu-r24/candidate/specials.json) and [Neutral B](../artifacts/cu-r24/candidate/contact.json) passed 14 move checks and 184 contact cases. All sampled active spear paths matched R22.
- [Full roster report](../artifacts/cu-r24/candidate/qualification.json) includes 29 Cú clips, 2723 unchanged named animations for other fighters including all 199 Bomberman clips, the offline boot audit, 126 fighter allocations, 23 callback checks and 79 regression tests.
- Live emulator and hardware play are open. Locomotion, select and victory poses, aerials, throws and other attacks outside this group received no new artistic review. Keep the live chariot slope and ledge retest on the list.

[Reopening the scene](../artifacts/cu-r24/replay.json) reproduced all ten new motion files byte for byte. The matched package and Blender scene are under extra_characters/CuChulainn on codex/cu-chulainn-r24. The build recipes live under scripts/cu_chulainn/r24. From the repository root with the matched local R22 and R23 inputs, run stage.py in a fresh artifact directory, build.py scoped candidate, then verify.py. Use the heavy-resource wrapper for each. The saved package already contains the ten new clips. To reauthor, run bake.py and package.py between staging and building.

ROM SHA-256 `e3f6d9e4ff2561ab3138db73238b307b2708b4f9e7feed15e735368e37fad0c8`
