# Scorpion guard and descent · December 19

[Play this ROM](../artifacts/n47/SCORPION-GUARD-20261219-SRAM32.z64) · [Compare both builds](../artifacts/n47/view/index.html) · [Guard and walk](../artifacts/n47/view/guard.gif) · [Jump and Up B](../artifacts/n47/view/descent.gif)

Pick **Scorpion 0x4D** on the Remix base roster. Use **32 KB SRAM** with a separate save from R42. The daily full-roster pick stays at R42.

## Check in a match

1. Idle facing both ways. Walk from a slow creep to full speed, then release. Look for space between the high fist and mask. Try the same thing with a second Scorpion.
2. Jump from a platform, delay the double jump, and watch him open out on the way down. Compare a short landing with a longer drop.
3. Use Up B on the ground and in the air. Try it high enough to finish the teleport punch and fall. Then try it diagonally near the floor. Watch whether he absorbs contact and returns to his guard cleanly.

## What changed

Jack liked the [sprint revision](scorpion-sprint.md). Both the run loop and running turn are byte-identical to that build. The new [stance](../artifacts/n47/view/stance.png) draws on [Scorpion’s UMK3 fighting stance and walk](https://www.mortalkombatwarehouse.com/umk3/scorpion/sprites/). He turns his chest, cocks the rear fist beside his head and keeps the lead hand down. His feet keep the same walking pace. The hands follow the weight shift with a slight delay. The original MK4 mesh and joint lengths are unchanged.

The [jump](../artifacts/n47/view/air.png) opens from the tuck into a toe-down descent with the rear leg trailing. Normal and double-jump falls each have a 36-tick loop. The old single-jump pose held after eight ticks. Up B keeps its punch and settles into a separate 40-tick fall, with the torso farther forward and the elbow pulled back. The heavier landing lasts the original 20 ticks. The engine still controls travel, airtime, contact and return of control.

I updated the [connecting poses](../artifacts/n47/view/joins.png) around the new guard and fall, including the returns from basic attacks. The [source scene](../artifacts/n47/workspace/extra_characters/Scorpion/scorpion.blend) and exported package are checkpointed together on `codex/scorpion-guard`, based on `codex/scorpion-sprint`. The shared checkout retains the previous installed roster.

The old Up B hitbox missed part of the right fist. Its local center moved from (18, −4, 4) to (18, 0, 4). The radius stays at 34. Damage and active ticks 28–31 are unchanged. The punch test now covers every fist vertex at three sizes in both directions.

## Evidence and limits

At the same camera scale, the revised rear hand clears the face and the two arms have different jobs through all three walks. The normal descent keeps a lifted guard. After Up B the rear hand pulls back toward the belt, making the two falls easier to tell apart. The [other angles](../artifacts/n47/view/angles.png) and [backflip](../artifacts/n47/view/flip.png) show the packed poses. The viewer omits world travel, stage collisions and teleport effects. Its example sequences use fixed cuts. The clips play at 60 ticks per second at 1×. The GIFs sample alternate ticks.

- [ROM proof](../artifacts/n47/Scorpion/phase-proof.json) covers the compiled model, 62 clips and 53 action routes. [Allocation](../artifacts/n47/Scorpion/heap.json) covers the 98-fighter scoped build.
- [Transition measurements](../artifacts/n47/measure.json) cover 73 joins. The largest endpoint difference was below 0.21 model units. The [guard and hit-frame checks](../artifacts/n47/guard-checks.json) compare the packed motions with the sprint build.
- [Playback](../artifacts/n47/original-center/native-loader.json), [jump selection](../artifacts/n47/original-center/turn-air.json), [attack commands](../artifacts/n47/original-center/basic-attacks.json) and [Up B](../artifacts/n47/Scorpion/up-b.json) are offline checks. The first three checks used the build immediately before the punch adjustment. [Exact comparison](../artifacts/n47/Scorpion/retest.json) ties that evidence to the unchanged motion data. I reran the Up B checks on the final ROM. Some status, particle and collision services are simulated. In particular, early ground contact during Up B uses a different route from landing after the full fall. A reused movement field may affect early landing cancels. This is an unconfirmed gameplay concern. I left those controls unchanged.

Live match and hardware results are open. This visual review covers the guard, walks, jumps, falls, landings and sampled connections. It does not qualify every attack, other special, grab, throw or presentation animation.

[Authoring](../scripts/ninja_rebuild/guard_pass.py) · [Package checks](../scripts/ninja_rebuild/guard_package.py) · [Viewer generator](../scripts/ninja_rebuild/guard_review.py)

ROM SHA-256 `d7bd3e6195df654adbff7895f699b2438e5c000efab60c6bb9b4b547f97d19fe`
