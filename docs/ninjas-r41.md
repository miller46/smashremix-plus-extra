# Scorpion and Sub-Zero | R41 standing poses

[Full roster](../Playtest/EXTRA29-20261219R41-NINJAS-SRAM96.z64) | [Rotate R40 and R41 together](../artifacts/n41/view/index.html) | [Motion preview](../artifacts/n41/view/standing.gif) | [Four stills](../artifacts/n41/view/standing.png)

Pick **Scorpion 0x64** and **Sub-Zero 0x67**. On EverDrive-64 PRO choose **SRAM96** and **Start Game / STD**. **Give R41 its own blank save.** Adding the preview file shifted later resource IDs in the generated character definitions. The save identity changed from `4c06a098c870aff6` to `ee091d665d39d13f`. The roster order is unchanged. No save was opened, reset or migrated.

## First look

Let both models turn on the selection screen, then confirm. Look at the arms in front view and the line from the head to the hips in profile. On the flat middle of Dream Land, leave the sticks alone. Check the hands, knees and heels from both sides. Take one step and stop.

| Waiting | Confirmed | Match |
| --- | --- | --- |
| [Turn and stance](../artifacts/n41/view/wait.png) | [Held pose](../artifacts/n41/view/held.png) | [Resting guard](../artifacts/n41/view/idle.png) |

The [original and fitted meshes](../artifacts/ninja-pose-r40/reference.png) already have a strong arch and a hood turned toward one shoulder. The [new poses](../scripts/ninja_gait_standing.py) bring the chest over the belt and turn the head forward. The upper arm and forearm lengths are unchanged. The fists reach the thighs with a slight elbow bend. The same posture on both sides of confirmation removes the former raised, splayed arms. In idle the arms lift into an easy guard. Scorpion leads a little farther and Sub-Zero brings his hand in. Both have a small breath.

In the offline comparison the back looks straighter, both wrists follow the forearms and the feet stay down. The broad angular shoulders and narrow waist are still visible. The [step comparison](../artifacts/n41/view/step.png) shows the switch to the old walk. Expect some change in head angle and hand placement when moving or starting an attack. The viewer cuts directly between local poses. Actual game blending, camera, slopes, input timing and repeated transitions need playtesting. Jack has not reviewed this build in Project64 or on N64.

## Selection camera

[Waiting in R40 and R41](../artifacts/n41/screens/waiting.png) | [Confirmation in R40 and R41](../artifacts/n41/screens/confirmation.png) | [R41 confirmation at 640 x 480](../artifacts/n41/screens/R41/frame-1-0.png)

The offline two-player capture uses the actual VS preview routine, the paired roster slots and a local GLideN64 rendering of the resulting display lists. In R41 both actors start in 0x10000. Confirmation finishes the turn after 18 updates and both reach 0x10004. Both poses draw all 741 triangles per fighter. The fixture leaves the cursors and roster inactive, so the panels show N/A. The match view in the comparison uses the decoded animation and a fixed side camera. Live gameplay and the in-match camera remain unverified.

## Scope and checks

- Menu actions 0 and 4 share each fighter's 275-tick `MENU_WAIT`. Scorpion gets a separate file for that loop. Results action 3 still uses his `MENU_SELECTED` and Sub-Zero's `MENU_WIN3`. Match idle retains 275 ticks for Scorpion and 60 for Sub-Zero. [Compiled routes](../artifacts/n41/view/review.json)
- The [compiled comparison](../artifacts/n41/candidate/comparison.json) found three changed animation payloads and one addition against R40. All 8,381 other payloads match after mapping IDs. The 22 changed dependency lists refer to the same resources. Mesh, texture, rig, moves, movement clips, victory and loss clips are unchanged. Other acting was outside this review.
- The [standing tests](../tests/test_ninja_standing.py) check posture, loop closure, hand alignment and boot placement. The older action joins still use the exact R40 combat guard at the start of TURN. The test pins that packet and bounds the displacement into the new idle separately. The two postures differ.
- [Full build](../artifacts/n41/candidate/build.json) | [Scorpion build](../artifacts/n41/Scorpion/build.json) | [Sub-Zero build](../artifacts/n41/SubZero/build.json). New actions and archived previous actions are in the matched scenes. Replay both with the normal character pipelines through the shared resource lease. The source checkpoint is `codex/ninjas-r41`.

[Qualification results](../artifacts/n41/candidate/qualification.json) include 20 focused tests, 81 roster tests, offline boot and memory checks for all 126 fighter records, four Tag Team scenarios and the existing static Castle checks. Both saved scenes regenerated the 120 animation packets byte for byte. [Scorpion replay](../artifacts/n41/Scorpion-repeat.json) | [Sub-Zero replay](../artifacts/n41/SubZero-repeat.json)

ROM SHA-256 `4b573b5d2d04d515d29d3a7cd36814b378be50b638a9fb4fb2da14efcebaa94c`.
