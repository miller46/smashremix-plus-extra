# Jack in motion · R34

[Play the full roster](../Playtest/EXTRA29-20261218R34-JACK-MOTION-SRAM96.z64) · [Watch the three sequences](../artifacts/j34/review/movement.gif) · [Compare with R33](../artifacts/j34/review/index.html)

Choose **Jack 0x65**. On EverDrive-64 PRO choose **SRAM96** and **Start Game / STD**. The save layout carries forward from R33.

## Try one match

- On Dream Land, dash from a standstill and let Jack run. Reverse twice, once early and once several strides in. Release the stick. Check the leading foot, the direction his skull faces and whether stopping feels immediate.
- Walk off a platform, then jump and double jump backward. Let him drop for a while and fast-fall on the second try. Watch whether both hands stay visible and how the boots meet the floor.
- Use aerial Up B high enough to see the descent. Compare the raised hands and uneven legs with the ordinary fall. Try landing during the move, then repeat from the ground. Try hitting him out of the turn or recovery with P2 and repeat after a stock.

## Motion review

The [R33 and R34 viewer](../artifacts/j34/review/index.html) uses the same camera and scale for the two sets of packed resources. I reviewed the 681 poses across the 19 revised clips frame by frame, plus front views of the run, running turn and both falls. The viewer offers seven sequences and 30 individual views. The GIFs sample every third tick. The viewer steps through all poses at a nominal 60 ticks per second with slower options. The combined Up B sequence holds each landing pose for two ticks to show the 24-tick recovery. The camera switches sides after a turn to follow the exit direction. Scripted sequences illustrate specific joins. The game determines when the player actually changes actions.

| Reviewed group | Offline verdict | Still to check in a match |
| --- | --- | --- |
| Walk, dash, run and brake | Acceptable offline. Jack reaches with the leading boot, drives it back under his body and brings the other heel up behind. The arms swing against the stride. The brake rocks back, then the shoulders settle. | Ground speed against the stage, abrupt release and dash canceled before the first stride. |
| [Turn and running turn](../artifacts/j34/review/reverse.gif) | Acceptable offline. The skull leads, the hips drop and the far boot steps around. The running turn keeps moving through the last nine ticks. The standing turn is still brisk. | Both facings, repeated stick changes and leaving the floor during a pivot. |
| [Jump squat, four jumps, fall and landing](../artifacts/j34/review/jump.gif) | Acceptable offline. The wrists and heels trail the body. The arms open into a 44-tick repeating descent. R33 held its last pose after tick 16. The hands settle after the knees take the weight. | Walk-offs, drift, fast-falls and foot contact when landing mid-cycle. |
| [Air Up B, special fall and special landing](../artifacts/j34/review/recovery.gif) | Acceptable offline. The arms rise unevenly and one knee lifts during a distinct 40-tick loop. The transition out of the spin is more continuous. The shoulders drop further on landing. | Early contact, ledge catch, interruption and the feel of the existing recovery delay. |
| Crouch, crouch idle and stand | Acceptable offline. Both boots stay still during the low hold. Jack scans ahead and his wrists move with his shoulders. | Rapid taps, shield transitions and release into a run. |

This review covers 19 of the 63 bound actions and their selected transitions. The other 44 actions and the separate hill entrance were **unreviewed** for acting in this pass. These include attacks, paired throws, the other specials, reactions, entry, taunt and results. The earlier R33 face and two-player checks remain open.

## Verification

- The [saved movement scene](../artifacts/j34/workspace/extra_characters/Skellington/night_stride.blend) retains the 26-bone rig, 70 Actions and earlier scenes. [Replaying the export](../artifacts/j34/replay.json) reproduced all 70 outputs. [Front](../artifacts/j34/workspace/artifacts/skellington/stride-poses/fall-front-sheet.png) and [side](../artifacts/j34/workspace/artifacts/skellington/stride-poses/fall-right-sheet.png) Blender samples show the saved descent. The costume, idle expressions, attack events, motion settings and physics routines carry over.
- The [pose audit](../artifacts/j34/export-d-audit.json) checks quarter-tick samples and ten transitions. The [transition check](../artifacts/j34/joins.json) measures the largest change in a vertex position between poses. At the handoff from aerial Up B to special fall it dropped from 305 mm to 0.84 mm in model space. Across the launch and attack through tick 28, the revised air Up B differs from R33 by at most 0.75 mm. The dash pose matches run at its frame 16 marker. The ordinary and aerial fall states select the same new repeating clip. The original turn markers are at ticks 4 and 19. The running turn grazes the model floor by about 1 mm at one sample, below visible scale here. The landing pose sets both feet down immediately. Which foot leads can change on contact, especially if a player lands mid-cycle. The leg adjustment is larger at some phases than in R33. Check it in a real match where the falling body also travels.
- [Fighter checks](../artifacts/j34/candidate/acting.json) and [roster checks](../artifacts/j34/candidate/qualification.json) are offline. Both builds passed 57 fighter checks, including both pivot facings, interrupted re-entry, the two loop flags and the Up B path. The full roster also passed 81 regression tests, the 126-fighter allocation scan and 23 Bomberman checks. The ROM comparison found 19 changed animations and 2,752 retained. The [scoped build](../artifacts/j34/scoped/qualification.json) uses 0x4D. Only the full roster uses 0x65. Neither emulator play nor hardware play has been confirmed.

Source checkpoint `codex/skellington-r34` descends from `codex/skellington-r33`. The matched local workspace and previews are under `artifacts/j34`.

ROM SHA-256 `dc112f75b15dca8be043d6ea0a3302e6b7791f034b86c36a4b0fb0c8505992a0`.
