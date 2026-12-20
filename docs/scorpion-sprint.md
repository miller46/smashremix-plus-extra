# Scorpion sprint · December 19

[Play the sprint revision](../artifacts/n46/SCORPION-SPRINT-20261219-SRAM32.z64) · [Interactive comparison](../artifacts/n46/view/index.html) · [Phase 2 and revised stride](../artifacts/n46/view/sprint.gif) · [One-third speed](../artifacts/n46/view/breakdown.gif) · [Scene](../artifacts/n46/workspace/extra_characters/Scorpion/scorpion.blend)

Pick **Scorpion 0x4D**. This is the Remix base roster with Scorpion added. Use **32 KB SRAM** and keep the save separate from the R42 full roster.

## Try a sustained run

Hold a run across a flat section for several strides. Try it facing the other way, then release, reverse hard and press A during a run. Watch the near elbow, the foot coming off the floor and the moment the knees pass. Repeat with a second Scorpion for frame pacing.

## What changed

Jack reopened the [Phase 2](scorpion-phase-two.md) run. Both fists stayed forward through the stride, and the knee rose abruptly while the feet overlapped. The visual reference was [Scorpion’s UMK3 run](https://www.mortalkombatwarehouse.com/umk3/scorpion/sprites/#run). The original poses for this rig bring the rear elbow close to the ribs and the other fist up toward chest height. The shoulders turn with the arm swing and the hips follow the legs. Peak forward wrist reach relative to the shoulder drops from 171 to 113 model units with the same bone lengths. The trailing leg pushes farther back, the heel folds up under the body and the shin opens before landing.

The revised [cycle](../artifacts/n46/view/cycle.png) shows all 20 ticks against Phase 2 at matching scale. [Other angles](../artifacts/n46/view/angles.png) show the arm clearance. The [connections](../artifacts/n46/view/connections.png) cover dash, braking, running turn and dash attack. The active dash strike, commands, speed, hit timing and the other 57 animations are unchanged. The animation still runs at the original brisk cadence. The real-time GIF samples alternating ticks and the slower one shows every tick. The moving marks represent the native 75 units of travel per tick. These are offline renders.

## Offline review

At the same side view, the rear elbow and the heel now pull back visibly on both sides. The hands stay close to the body through the passing pose. The lower knee arc gives the legs more room, and the head bobs less. The cycle still moves quickly at three strides per second. The comparison viewer includes the approach, release, reversal and attack. Rotate the view or step through the 20 run ticks with the arrow keys. These clips use fixed cuts at specific ticks. A mid-stride interruption may look different in a match. The other 57 clips received no new artistic review.

## Verification

[Compiled files](../artifacts/n46/Scorpion/phase-proof.json) · [Gait comparison](../artifacts/n46/comparison.json) · [Body handoffs](../artifacts/n46/measure.json) · [Run physics](../artifacts/n46/Scorpion/native-loader.json) · [Running turn](../artifacts/n46/Scorpion/turn-air.json) · [Dash attack](../artifacts/n46/Scorpion/basic-attacks.json) · [Allocation](../artifacts/n46/Scorpion/heap.json)

The saved scene reproduced the five changed clips and both model resources. The assembled ROM matched all 62 packets and 49 checked in-match action routes. The largest displacement in 11 pose handoffs was under 0.18 model units. The native tests covered the dash threshold and a full 20-tick run in both directions. The largest boot displacement during a three-sample plant was 0.64 game units. Live input at different points of the stride, performance in Project64 and hardware play still need a match.

[Run authoring](../scripts/ninja_rebuild/run_pass.py) · [Package validation](../scripts/ninja_rebuild/run_package.py) · [Comparison generator](../scripts/ninja_rebuild/run_review.py)

The source checkpoint is `codex/scorpion-sprint` on top of `codex/scorpion-phase2`. The scoped build is in `artifacts/n46/workspace`. Run the existing Phase 2 check scripts with `--sprint` to target this capture. The shared checkout retains its previous installed roster.

ROM SHA-256 `6be873d03c8990dbc79d1d64cacaa7ca753f56c1a7c7464db753272eb40c8df6`
