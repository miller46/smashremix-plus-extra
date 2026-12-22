# High punches and uppercut · N49

[Play the two-fighter ROM](../artifacts/n49/MK-PUNCHES-20261219-SRAM32.z64) · [Full speed](../artifacts/n49/view/attacks.gif) · [Compare the motion](../artifacts/n49/view/index.html) · [Costume-free silhouettes](../artifacts/n49/view/silhouette.png)

Pick **Scorpion 0x4D** and **Sub-Zero 0x4E** on the Remix base roster. Use **32 KB SRAM** with a separate save from the R42 full roster. N48 and N49 have the same save layout.

## What to try

1. Hold A on level ground, then release during each hand’s punch. Check whether both fists snap out quickly and whether the fighter keeps his weight forward through the string. Try one tap and two quick taps.
2. Try an immediate Up Smash, then hold a charge if enabled. Watch the drop, the free arm swinging behind, and the fist hooking back over the brow. Try a target standing in front, then one coming down from above.
3. Swap sides and fighters. Check the reach against a shield, a standing opponent and a crouch. The punch windows and damage carry over from [N48](mk-attacks.md). Moving the hand also moves the hitbox attached to it.

## Review

The [classic punching sequence](https://www.mortalkombatwarehouse.com/umk3/scorpion/sprites/) informed the rear toe pivot, opposite arm and uppercut finish. Each fighter uses his own saved mesh and rig. [Scorpion](../artifacts/n49/view/Scorpion-compare.png) and [Sub-Zero](../artifacts/n49/view/SubZero-compare.png) comparisons alternate the previous and revised poses at the same scale. Choose **Silhouette** in the viewer to check the action without the identifying colors. The charge preview adds a half-second hold.

| Coverage | Offline verdict | What remains |
| --- | --- | --- |
| Lead and rear high punches on each rig, four clips | Acceptable offline. The shoulder follows the arm forward while the other hand pulls in. The arm is nearly straight by tick 3 and stays there through tick 6. Both transitions match at tick 10. | Judge pressure and reach against a second player. |
| Both uppercuts, two clips | Acceptable offline. The bent arm rises from outside the knee, the off arm trails, and the head looks up into a longer, hooked finish. The most foreshortened angle still hides part of the raised forearm behind the shoulder. | Check the active arc and recovery at match speed, especially against a landing opponent. |
| All other movement, attacks, reactions and presentation | Unreviewed in this pass. The previous kicks, running and falls are byte-identical. | Earlier manual checks remain open. |

At tick 3 the inside elbow angle went from 130–133° to about 176° on both bodies. Across the active ticks the furthest wrist position on the high punches moved forward by 43–69 game units, while the uppercut’s peak forward reach moved inward by 47–51 units. These figures describe wrist travel. A live target’s position and collision geometry determine the hit.

The review covers six revised clips and their guard, chain and charge transitions. [Packed joint measurements](../artifacts/n49/view/review.json) include the previous and new wrist paths. [Compiled tests](../artifacts/n49/Pair/commands.json) cover 12 successive handoffs per fighter, buffered taps, release to idle, remapped attack input, smash charging, and 468 active-frame samples including the unchanged kicks. The tests simulate status loading, the animation clock and some engine services. Playback omits hitstop and opponent reactions. Live Project64 and hardware results are pending.

## Checkpoint

Continue from `codex/mk-punches` or `artifacts/n49/workspace/extra_characters`. The [pose targets](../scripts/ninja_rebuild/arcade_moves.py) and [two rig adapters](../scripts/ninja_rebuild/arcade_author.py) use the N48 input packages. Pass `hands` after Blender’s argument separator to write only these three actions per fighter, then use `hands repeat` to verify the saved scenes. The [package checks](../scripts/ninja_rebuild/arcade_package.py), [compiled checks](../scripts/ninja_rebuild/arcade_checks.py) and [review](../scripts/ninja_rebuild/arcade_review.py) use the same `hands` option. Use the shared lease and existing dependencies.

ROM SHA-256 `4606197147601b12f7bc8992d2b3bed77dee03993170b081a7ed4409698b94b0`.
