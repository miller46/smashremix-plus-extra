# Jack Skellington · Pumpkin King R33

[Play the full roster](../Playtest/EXTRA29-20261218R33-SKELLINGTON-SRAM96.z64) · [Watch the idle](../artifacts/j33/review/comparison.gif) · [Compare all eight actions](../artifacts/j33/review/index.html) · [Inspect the eyes](../artifacts/j33/export-e/eyes.png)

Pick **Jack 0x65**. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**. R33 carries forward the R32 save layout. The local comparison viewer runs at 60 animation ticks per second by default. Choose **From a distance** or **Close-up**, pause and step through the two builds at the same scale. Travel stays in place for comparison.

## Try one match

Give Jack three seconds on Dream Land. Watch him take a half-step, lean in to inspect his opponent and turn a palm up. Turn around and repeat. Can you tell when curiosity turns into amusement from the regular camera?

Pick two Jacks. Hit or grab one in the middle of each expression. Check that only the interrupted fighter loses the look. Try Head Toss and Fright, a run reversal and a backward double jump. Watch the feet as he lands. Repeat after a stock and in a second match. The earlier speed, jump height and grounded versus aerial Up B checks are still open. Check contact against short and large opponents as described on the local R20 match card.

## What changed

| Action | What to watch |
| --- | --- |
| Idle | R32 stacked his arms in profile. The new step separates them and turns the bat tie toward the camera. Look for the curious brow on ticks 62–92 and the smile on 113–133. |
| Character select | He tips his head and answers with a flick of his wrist. |
| Walk and run | The shoulders turn against the stride and his wrists follow his elbows. The steps and travel settings carry over. |
| Forward and back jumps, grounded and aerial | One knee leads while the other leg trails. The scissor motion gives the long legs a clearer silhouette. Jump height and attack timing are unchanged. |

The tie spreads wider and its tips lift. The exporter deepens the eye sockets and grin and brings up the pinstripes. The original textures remain in the scene. The eye pieces draw only during those two idle windows.

**Visual verdict.** At a distance the step and palm turn sell the performance most clearly. The questioning look works best from the front. The eyelids have visible facets at high magnification, and the original gap between the jaws is visible from the side. The hand passes in front of the chest in the front view. The four jump changes are more restrained. The knees still overlap briefly in profile as the legs cross. Check these details with the game lighting.

## Evidence and limits

- The [saved scene](../artifacts/j33/workspace/extra_characters/Skellington/pumpkin_king.blend) retains the supplied 26-bone rig and 70 Actions. Eight of the 63 active bindings changed. The hill entrance has a separate scene. The [replay](../artifacts/j33/replay.json) reproduced all 70 package outputs from the matched inputs.
- The [offline comparison](../artifacts/j33/review/index.html) uses the packed R32 and R33 geometry and motion. I reviewed all eight revised actions frame by frame with three angles for idle. All 846 R33 frames in these ten views fit inside the full-figure preview. The 2.67-second idle GIF samples every third tick. In the [pose check](../artifacts/j33/export-e/motion-audit.json), every revised clip matched the original bone transforms at both ends. Neither foot drifted on idle ticks 18–142. The [Blender side view](../artifacts/j33/workspace/artifacts/skellington/check-poses/idle-right-sheet.png) and [front view](../artifacts/j33/workspace/artifacts/skellington/check-poses/idle-front-sheet.png) show six poses each.
- [Jack’s 55 checks](../artifacts/j33/candidate/acting.json) cover the expression timers, draw restoration, hill, throws, smashes and selection. [Full roster checks](../artifacts/j33/candidate/qualification.json) cover 81 regression cases, 126 fighter bindings, boot data and the R32 save layout. Exactly eight animations changed, with 2,763 retained. The scoped test ROM uses slot 0x4D. The full roster uses 0x65.
- This is an offline review. Stage lighting, camera, timing on a controller, real interruptions, landing transitions and two-player behavior still need emulator and N64 play. Attacks, throws with a victim, specials, reactions, entrance, taunt and results were outside this visual pass.

The source checkpoint is `codex/skellington-r33` over `codex/cu-chulainn-r32`. The working copy is in `artifacts/j33/workspace`. The ROM and local previews stay with the playtest checkout.

ROM SHA-256 `d3481b80a36abe1970aea95603f9343c2aaf0f4b93e547261a4b6c2cd935e42d`.
