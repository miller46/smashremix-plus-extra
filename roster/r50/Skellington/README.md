# Skellington in motion · R34

Use **night_stride.blend** in Blender 5.2 for current edits. R34 changes 19 of 63 active motion bindings. The 70 saved Actions include the unchanged battle idle, head looks and selection gesture. The model and separate hill files remain identical to R33. The R33 scene and source record stay with the package.

The 44-tick ordinary fall and 40-tick special fall loop. Each jump opens into the first ordinary fall pose. Air Up B opens into the special fall after its attack ends. Run contacts stay on ticks 0 and 16, dash reaches run on 16 and the turn markers remain on 4 and 19. The native movement and facing callbacks are unchanged.

Use the locked environment and run scripts/build-skellington.ps1 under one scripts/heavy_resource.py lease. The R34 pipeline reproduces all 70 outputs against night_stride.json and checks the exact set of changes against R33. Keep the full scene, recorded actions, model and exported moves together. Keep the parent scenes for provenance. The older notes below describe the R33 pass.

# Skellington Â· Pumpkin King

The archived R33 scene is **pumpkin_king.blend** in Blender 5.2. The 70 saved Actions include the 63 active bindings in animation_sources.json. The original skellington.blend, returned movement_feedback.blend and separate entry_hill.blend are retained. The compiled hill uses the original entrance animation and prop.

## Performance

Jack steps forward, cocks his head and offers a hand. The raised brow appears on idle frames 62 through 92. The smiling eyes appear on 113 through 133. Both are optional rigid pieces parented to the skull. They are hidden in the ordinary scene. Each appears over the normal head only for its own battle draw, then the native pointers are restored. The held skull, projectile and Fright face have their own displays.

Select, walk, run and the four jump takes preserve their original durations, markers and end poses. The costume uses a wider bat tie and two native material curves. The original eight textures remain packed and unchanged in the scene. The export applies the curves when encoding the RGBA16 textures.

## Replay and build

Run scripts/build-skellington.ps1 from the repository root with the locked environment and the original local game inputs. Its export step calls scripts/skellington_pipeline.py. The R33 module replays the saved scene through skellington_humanoid and the existing movement codec. It verifies 70 files against pumpkin_king.json including the two hill resources. The manifest records the parent scene, revised Actions, retained bindings and output hashes. The earlier movement_feedback.json is the parent record.

To revise this take, work in a fresh copy. Keep HumanoidRig, the 26-bone profile, the markers and the binding names. Only the pelvis may translate. Keep the model, all motion packets and the generated move and model data together. The one-time authoring scripts and the packed viewer live under scripts/skellington/r33. The build reads the saved take directly. Use scripts/heavy_resource.py once around either the PowerShell wrapper or a direct pipeline run.

The checked ROM and manual playtest items are listed in the [R33 notes](../../docs/skellington-r33.md).

## Source provenance and one-time preparation

The requested [Models Resource asset 284121](https://models.spriters-resource.com/playstation_2/kh2/asset/284121/)
is Jack Skellington from Kingdom Hearts II for PlayStation 2, ripped by
**Roxas358**. Its readme says credit is not required; provenance is retained here.
Source ZIP SHA-256:
`385b66dd3534ec2309d87a8994dfc9b3c5453da71ef3359e75ed7038c51cbadb`.

The supplied SMD provides 3,013 triangles and 246 reference nodes. Its body,
finger, face and coat weights are used to fit rigid regions to the existing
26-joint rig. Finger/face/coat bones are not added to the game skeleton.
`scripts/skellington/import_model.py` records fitting, joint caps and the fixed
held/scary alternatives. The companion OBJ confirms that SMD V coordinates
must be inverted. `prepare_textures.py` uses the locked Pillow dependency to
prepare two 128Ã—64 atlases as eight packed 64Ã—32 RGBA16 tiles.
`create_actions.py` records the initial choreography. These are one-time
authoring tools; rerunning them is not the normal edit/build workflow.
`import_animation_return.py` records the audited Action-only import, and
`create_scare_head.py` records the new scare expression. The saved `.blend` owns
the current animation/asset edits; do not regenerate the initial Actions.

The foundation rig comes from `16aeaa2`, with the required export improvements
carried over from Boris. The repository itself branches from updated upstream
`main` at `62fef3b` and uses its pinned native submodule `5e04fe7`. The main
checkout's Gengar development merge was excluded after its Gengar-only submodule
hooks prevented an independent character build. Boris and the separate Humanoid
checkout remain independent.
