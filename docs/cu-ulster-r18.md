# Cú Chulainn · The Hound of Ulster

[Play R18](../Playtest/EXTRA29-20261216R18-CU-CHULAINN-SRAM96.z64) · [Compare R17 with R18](../artifacts/cu-r18/review/C%C3%BA%20Chulainn%20-%20R17%20and%20R18.png) · [Ready stance](../artifacts/cu-r18/review/IDLE.gif) · [R17 fallback](../Playtest/EXTRA29-20261216R17-BOMBERMAN-SRAM96.z64)

Pick **Cú Chulainn 0x54**. Bomberman remains **0x4F**. Use **SRAM96** and **Start Game / STD** on EverDrive-64 PRO. The ROM starts with SHA-256 `bad35079`. The matching [Project64 profile](../artifacts/cu-r18/candidate/Project64.rdb) is available separately. No emulator settings or saves were changed.

## A short match

Start on a familiar stage with a second fighter. Let Cú settle, face each way, walk and dash, then stop and reverse. Look for the diagonal stance, space between the feet, forward shield and red mantle. Try a forward tilt, neutral B, up B and down B. Check that the right hand returns to its normal display and the cloak stays readable as he boards and leaves the chariot. Finish the round and return to character select.

## Design

Five supplied references informed three directions. The fitted costume uses the bare-chested Hound, with a cobalt mask and shoulder coil, swept gold hair, heraldic sun clasps, an ivory pelt, a folded red mantle and split linen over short red cloth. The leather side panels follow the thighs. The folds, boots and metalwork use baked vertex colors under the native smooth-shading mode. The shield has a shaded bronze rim and deep green face. Its geometry and attachment are preserved. The cloak follows the torso and the mane follows the head.

This release uses **one new costume** across the existing R17 selection slots. The armored Champion and Last Stand are concept alternatives. R17 uses the projectile and hurley kit. The uncommitted melee-thrust, audio, additional motions and external tint file remain separate.

## Source and build

R18 starts from `53960dfb780d163c5a720311184754aaa8571c28` and its qualified [R17 build inputs](../artifacts/bomberman-r17-20261216/candidate/qualification.json). The separate R18 workspace avoids all pending packages in the shared checkout. The [matched Blender source](../artifacts/cu-r18/workspace/extra_characters/CuChulainn/cu_chulainn.blend) has 28 actions. All 15 non-idle native clips, original rig, bindings for combat, projectile, mounts and physical prop geometry are preserved. The original idle is retained in the scene. The live Idle binding selects the new action `CU_ULSTER_GUARD`. The right-hand and vehicle display locations were regenerated for the new geometry.

| Item | R17 | R18 |
| --- | ---: | ---: |
| Human mesh triangles | 3,826 | 3,954 |
| Actor with shield and spear | 4,174 | 4,302 |
| Raw character resource, bytes | 247,440 | 250,080 |
| Idle duration, ticks | 60 | 96 |

The [scoped capture](../artifacts/cu-r18/scoped/visual-verification.json) is a different ROM, with Cú at 0x4D. Use the full roster linked at the top for play.

## Offline checks

The [compiled comparison](../artifacts/cu-r18/candidate/native-File-delta.json) accounts for all 8,351 native files. Only Cú's main table, character data, idle, and the two portrait copies in the shared select file differ. All 199 Bomberman motion files match R17. The [visual readback](../artifacts/cu-r18/candidate/visual-verification.json) verifies the character resource after stock icon processing, both palette and shading data, and the 2,048 portrait bytes. The [guard check](../artifacts/cu-r18/candidate/guard.json) follows the compiled action entry, confirms a closed loop and measures left and right sole motion across all 97 samples. Maximum drift is 1.08 native units or less.

[Qualification](../artifacts/cu-r18/candidate/qualification.json) · [Boot](../artifacts/cu-r18/candidate/boot.json) · [Motion allocation](../artifacts/cu-r18/candidate/motion-heap.json) · [Regression log](../artifacts/cu-r18/candidate/regressions.log)

## Reproduction

The release branch contains the matched package and the R18 helpers under `scripts/cu_chulainn/r18`. Use the local locked Python environment and one `scripts/heavy_resource.py` lease per job. Work in a fresh capture directory with the qualified R17 workspace, R8 qualification helpers and original donor available. Keep the existing capture intact. Run `stage.py`, then `build.py scoped candidate`, followed by `qualify.py scoped` and `qualify.py candidate`. The release-specific checks use the matching SRAM96 file inventory. The ordinary hurley-only re-export path still targets its historical model hash.

To re-author the mesh, open the R17 scene in background Blender with two threads and run `scripts/cu_chulainn/ulster.py` with a fresh evidence folder after `--`. The saved scene, guard binding and donor outputs feed `export_signatures.py --finishing --bindings <evidence>/bindings.json --donor-dir <evidence> --output-dir <evidence>/export` inside Blender. Use `package.py <evidence-folder-name>` to regenerate the display constants and native UI. The checked-in package already contains those results.


## Visual review and remaining work

I checked the [Blender front](../artifacts/cu-r18/source-review/front-000.png), [side](../artifacts/cu-r18/source-review/side-000.png) and [three-quarter](../artifacts/cu-r18/source-review/three-quarter-000.png) against the compiled model. The shoulders, gold mane and red cloak stay distinct in the side view. The new eye paint and cheek planes carry the face in the portrait. Armor and cloth move rigidly with the skeleton.

I reviewed the standing loop and sampled both facing directions in the [walk](../artifacts/cu-r18/review/Walk2.gif), [run](../artifacts/cu-r18/review/Run.gif), [crouch](../artifacts/cu-r18/review/Crouch.gif), [jump](../artifacts/cu-r18/review/JumpF.gif), [hurley](../artifacts/cu-r18/review/HURLEY_MID.gif), [throw](../artifacts/cu-r18/review/SPEAR_GROUND.gif), [recovery](../artifacts/cu-r18/review/SWORD_GROUND.gif) and [chariot](../artifacts/cu-r18/review/MOUNT_RUN.gif). The inherited run can still carry the shield behind him. The hurley and projectile clips start much more upright than the new stance. Check the transitions in a live match. These are local-space previews from ROM data, sampled every two ticks. Some moving props can leave the preview frame. They omit stage travel, runtime blending and projectile effects. The full move list, live camera behavior, emulator and hardware checks remain open.

ROM SHA-256 `bad3507968c5f8317da125e029e3469de8c081fee264377c8dfa0dbb55d8716d`.

