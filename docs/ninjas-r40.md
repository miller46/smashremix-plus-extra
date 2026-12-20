# Scorpion and Sub-Zero · R40

[Play the full roster](../Playtest/EXTRA29-20261219R40-NINJAS-SRAM96.z64) · [Watch highlights](../artifacts/n40/view/final/comparison.gif) · [Rotate the R39/R40 comparison](../artifacts/n40/view/final/index.html) · [Pose sheet](../artifacts/n40/view/final/comparison.png)

Choose **Scorpion 0x64** and **Sub-Zero 0x67**. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**. Keep pre-R38 saves separate. For the first match use the flat middle of Dream Land.

1. Jump away, double jump back, then let both ninjas fall. Look for separate boots on the way down. Watch the arc of Sub-Zero’s right knee in up air.
2. Trade back kicks, down airs and grabs. Hold for a moment before throwing in each direction. Watch the opponent’s height and facing at the grip, the turn and release.
3. Use each B move from a jump. Land, take a step and try another attack. Watch for a shoulder or hip snapping back when control returns. Let the results screen play.

## Direction

Scorpion starts from a low, reaching guard. The leading knee folds first, the rear leg trails and the free hand pulls back as he strikes. He challenges with his lead fist and snaps it back to his ribs. On a loss his shoulders drop and his head turns away. Sub-Zero stays taller with a shorter guard. He brings his hands together deliberately, looks toward the opening hand, then bows with both hands close on a loss.

The first R40 study still sent the up-air ankle across the body in one frame. The second fixed the ankle but let the knee swap sides as the foot crossed hip height. The [revised pose solver](../scripts/ninja_gait_acting.py) rotates the thigh forward first, lets the shin catch up and unwinds both through recovery. The back kick now drives through the heel. The back throw keeps the release wrist outside the shoulder as the torso turns. Compare the [first study](../artifacts/n40/view/trial/steps.png) and [revised export](../artifacts/n40/view/take4/steps.png).

## Coverage and artistic review

The [R39 handoff](ninjas-r39.md) left 27 Scorpion clips and 29 Sub-Zero clips. All 56 have new acting. Six adjoining clips changed to share the new endpoints. Both entrance finishes now continue the opening pose, both grounded Up B recoveries meet the new exhausted fall, and Scorpion’s neutral and forward aerials use the same guard as the rest of his jumps. Each fighter has 31 revised clips in R40. The remaining 57 packaged animations carry over from R39.

[Kick arcs](../artifacts/n40/view/final/steps86.png) · [Reverse throw and cast views](../artifacts/n40/view/final/steps-75.png) · [Entrances and results](../artifacts/n40/view/final/steps32.png)

Open **Sequences** and **All 31 pairs** for the full reel. The 12 shorter sequences show connections. Successful grabs cut into the pull at tick 7. The jump starts at squat tick 4. Switch on **Leg guides**, pause Sub-Zero’s up air, and step from tick 0 through 22. The viewer draws decoded poses from both builds with the same camera and the supplied textured models. It includes the engine’s backflip rotation once. The GIF samples every second tick at nominal speed.

The verdicts cover sampled poses and motion paths. Full-speed artistic acceptance of every action, engine interruptions, motion across the stage, props, effects and camera changes remain open. The direct cuts in the viewer are editing aids. They do not simulate a game session.

| Group | Count | Verdict on R40 | What to check in a match |
| --- | ---: | --- | --- |
| Forward and backward jumps, double jumps, fall and aerial fall | 12 | Acceptable offline. Bent knees open out of the tuck, with a restrained hand lag in the short fall loop. The boots briefly overlap during the flip. | Fast fall, ledge clearance, repeated jumps and landing at different heights. |
| Neutral, forward, back, up and down aerials | 10 | Acceptable offline. The high kick reads as a complete arc. Scorpion’s neutral-air knees are crowded from a straight side view. | Check the five-tick high kick at game speed and the silhouette against a moving opponent. |
| Aerial landings | 10 | Acceptable offline. The knees absorb the impact before the shoulders settle. Down air has the deepest catch. | Interrupt a strike near the floor. Check slopes and early and late automatic cancels. |
| Dash attack, reach, pull and both throws | 10 | Acceptable offline for the attacker. The back throw now turns from the hips and opens the elbow. | Check the held fighter, facing and separation against both short and tall bodies. |
| Air specials, grounded Up B bridge and special fall | 10 | Acceptable offline for body acting. The free legs react to the cast, and ground and air recovery lead into the same tired pose. | Check projectile origins, the teleport’s disappearance and first visible punch, the missed slide and landing after Up B. |
| Entrance start and finish, two victories and defeat | 10 | Acceptable offline. The challenge and the salute have distinct silhouettes. | Check both spawn directions, menu viewpoint and interrupted results. |
| Other actions and live context | — | Unreviewed this pass. R39 stance and walking resources are unchanged. | Shield, crouch, hurt, ledge actions, respawn and inherited actions remain separate live checks. |

[Scorpion sheets](../artifacts/n40/view/final/Scorpion-1.png) · [Landings and throws](../artifacts/n40/view/final/Scorpion-2.png) · [Specials and results](../artifacts/n40/view/final/Scorpion-3.png)

[Sub-Zero sheets](../artifacts/n40/view/final/SubZero-1.png) · [Landings and throws](../artifacts/n40/view/final/SubZero-2.png) · [Specials and results](../artifacts/n40/view/final/SubZero-3.png)

## Evidence

The [pose audit](../artifacts/n40/take4/audit.json) compared 88 endpoint pairs, including grip to throw, squat to jump, connected falls and return to guard. The largest joint difference was under 0.55 model units. In 288 active joint samples the largest position change from R39 was 0.82 model units or less. These measurements cover the checked sockets at the original ticks. Moving a torso or free limb can still change where it takes a hit. During the dash attack the lowest boot briefly moves about three model units from the local floor.

The [compiled comparison](../artifacts/n40/candidate/comparison.json) found exactly 62 animation changes. The other 8,322 file entries, all event tables and the save layout match R39. The supplied rigs, mesh, materials, textures, damage, movement attributes, native jump rotation and dash travel are preserved. Reopening the two scenes and repeating the [export](../scripts/ninja_gait_export.py) reproduced all 119 animations and both matched packages. The R39 actions remain available in the scenes.

The [comparison viewer](../artifacts/n40/view/final/review.json) contains 4,738 matched whole-tick poses from the 62 revisions and their R39 counterparts. The navigation test exercised all pairs, sequences, both fighter selectors, stepping, leg guides and camera presets with simulated canvas output. The in-app browser blocked the local file URL. In-browser playback remains unverified.

Scorpion’s 19 [special checks](../artifacts/n40/candidate/special-checks.json) and 14 [spear callback checks](../artifacts/n40/contact/r40.callbacks.json) passed. The [contact samples](../artifacts/n40/contact/r40.json) include grounded Kirby and Mario at fixed distances. They omit moving targets and live stage collision.

The full-roster [release checks](../artifacts/n40/candidate/qualification.json) include 81 roster regressions, 17 targeted tests, an offline boot check, 126 fighters in the animation memory scan, and four Tag Team loads with replacements. The long Hyrule Castle hardware check from [R38](cu-fall-r38.md) remains open.

The [28 grab checks](../artifacts/n40/candidate/grabs.json) passed using the full roster. Both directions of both throws held the test opponent’s attachment point on the right wrist through release at all 144 sampled ticks. The fixture checks a simulated victim and omits live character rendering and stage collision. The first comparison mistakenly compared the source body directly with the linked ROM body. The corrected checks compare like representations against R39. The full-roster test also verifies the existing DK, Boris and Skellington hooks against their exact symbols and R39 bytes.

Source checkpoint `codex/ninjas-r40` follows `codex/ninjas-r39`. ROM SHA-256 `74fb9d4a2a56feacc061746a581877db2b7fbf4187696d004f5b502fa9f183eb`.
