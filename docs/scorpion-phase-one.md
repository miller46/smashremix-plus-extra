# Scorpion Phase 1 · December 19

[Scorpion test ROM](../artifacts/n44/SCORPION-PHASE1-20261219-SRAM32.z64) · [Compare with R42](../artifacts/n44/view/index.html) · [Editable native scene](../artifacts/n44/workspace/extra_characters/Scorpion/scorpion.blend)

This build adds **Scorpion 0x4D** to the Remix base roster. It uses **legacy 32 KB SRAM**. Use a separate save from the R42 full roster. On EverDrive-64 PRO use SRAM 32 KB and Start Game / STD. Leave R42 available for the other extra fighters, including Sub-Zero.

## One short match

1. Pick Scorpion. Check both the waiting pose and the pose after confirmation.
2. On the flat center of Dream Land, stand still facing each way. Watch the hood and collar, the back of the belt and the top of the thigh.
3. Ease into a slow step, increase to medium and fast walking, then release. Check that the knees bend forward and the wrists stay in guard. Watch for a sudden change in height or a sliding foot.
4. Crouch, hold, release and repeat facing the other way. Check the rear knee, sash and heel. Try a second Scorpion to check frame rate.

## What changed

The new native rig keeps the engine’s 26 joint roles, places the hip sockets under a shared waist and spine pivot, and uses native limb axes. Scorpion has his own crouch entry, hold and exit. The 85, 95 and 64 tick walk clocks and gameplay event offsets are preserved. The moving guard is lower than idle. The 21 cropped RGBA16 textures retain the supplied source detail. The packed character resource shrank from 198,352 to 141,152 bytes before appender data. The mesh grew from 741 to 1,184 triangles. Hardware performance needs testing.

The other 54 owned actions received a compatibility conversion for the new skeleton. Entry and selection include short joins. Existing attack, special, sound and physics logic remains. Old source ledgers and the earlier body material profile in the package describe R42 history. Use the Phase 1 manifest, scene and bindings together. The isolated package and review tools are saved on `codex/scorpion-phase1`. The shared checkout’s installed fighters remain on their previous versions.

## What passed offline

- [Build receipt](../artifacts/n44/Scorpion/build.json) and [ROM comparison](../artifacts/n44/Scorpion/phase-proof.json) verify the assembled ID and action routes, both model detail levels and all 62 animation packets. Reopening the scene reproduced both resources and every owned animation byte for byte.
- [Native allocation](../artifacts/n44/Scorpion/heap.json) scanned 98 fighter slots and allocated 12,304 bytes for each animation bank. [Loader checks](../artifacts/n44/Scorpion/native-loader.json) matched all 25 body nodes at the start of the seven in-match actions, checked 631 root clock observations and exercised 72 native walk phase conversions in both directions.
- Native selection in two player ports emitted all 1,184 body triangles in both render contexts before and after confirmation. [Waiting](../artifacts/n44/screens/p2-frame-0-0.png) · [Confirmed](../artifacts/n44/screens/p2-frame-1-0.png). These images replay captured display lists with GLideN64. The test fixture leaves unrelated menu elements unpopulated.
- [Standing profiles](../artifacts/n44/view/comparison.png) · [Walking](../artifacts/n44/view/steps.png) · [Gait reel](../artifacts/n44/view/gait.gif) · [Crouch](../artifacts/n44/view/crouch.png) · [Packed measurements](../artifacts/n44/view/motion-check.json). In the eight main clips, knees bent forward, collar and hood overlapped vertically and the lower boot remained within 0.63 model units of the floor. The idle to crouch and return poses match at each boundary. The guard reads more clearly in profile. The rear shin folds tightly in deep crouch. The viewer omits game travel and real status blending.
- [Other action samples](../artifacts/n44/view/transition.png) cover selection, entry, jab, dash and grounded spear. The brief selection flourish shows some foot lift. Those actions and the rest of the library still need individual review. No live Project64 or N64 result is recorded. Hitbox alignment, inherited motions and in-match pacing remain open.

ROM SHA-256 `31afd5c9f6fdb8f47facdd211f9534e8fca41f8ee0a36333b3f7bde037251313`.

## Source and replay

The matched build workspace is `artifacts/n44/workspace`. The earlier R42 workspace provides the previous action data. The editable study lives at `artifacts/n43/Scorpion.blend`. Use the existing heavy resource wrapper for every job. The local `artifacts/n44/pack.py repeat` runs Blender with `scripts/ninja_rebuild/phase_one.py` in repeat mode and checks the exported bytes against the saved package. The regular R42 source guards still apply to the earlier fighters. Use the Phase 1 scripts for this isolated prototype.

Run the scripts under `scripts/ninja_rebuild/phase_checks` from the repository root with the locked environment. `proof.py verify heap` checks the captured ROM and memory requests. `loader.py` checks the native motion routines. `view/build.py` and `motion_check.py` regenerate the motion evidence. The scoped build used `character_appender.py --single_character Scorpion` followed by `patch_extra.bat` in the isolated workspace, with canonical InputDelay.
