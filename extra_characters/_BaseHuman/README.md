# Base Human source

[H04 playtest](../../docs/base-human.md) · [Design plan](../../docs/base-human-plan.md)

Edit [people.json](people.json) for the three samples. Each row sets the visible build, waist, head, scale, hairstyle, palette, jacket and glasses. A named override selects an Action in [motions.blend](motions.blend). Tall uses `"overrides": {"TAUNT": "SALUTE"}`. The other two inherit the entire [binding list](bindings.json). Keep exactly three examples for the comparison viewer. Replace one row to test another person.

The [body builder](../../scripts/base_human/body.py) is the editable source for the original mesh sections. The common scene holds the rig and motion library. The [fitting step](../../scripts/base_human/fit.py) adds each body and its packed cloth badge, saves a self-contained fighter scene, reopens it, checks its Action curves against the exported library and packs the actual saved mesh. The per-person scenes and matched exports live together under the private run's `fighters/` directory. Preserve those folders if experimenting with a scene. Bring lasting changes back into the library, body builder or profile before regenerating.

The [rules](rules) define the shared moves. The appender applies the model scale and body hurtboxes separately from weight. Accessories have no separate hurtboxes. A special with different timing or behavior needs matching event and action code. The current override check supports same-clock replacements, with independent acting beats for the taunt.

## Rebuild the comparison

From the repository root with the locked Python environment, Blender 5.2 and Node available, use a fresh version.

```powershell
./scripts/build-base-human.ps1 -Version H05
```

The [wrapper](../../scripts/build-base-human.ps1) exports the shared library once, fits three bodies, generates the menu art and assembles in an isolated copy with banked saves. It checks the fresh ROM and writes the viewer. With the example version, the results go to `artifacts/base-human/H05-input/H05/`. Each heavy step takes the existing lease. Leave the normal appender and installed fighters alone. The underscore keeps these prototypes off the daily roster.

The [H04 blocking pass](../../scripts/base_human/polish.py) is an optional authoring tool. To reproduce it, put a copy of the H03 library from `d9de4653` in a fresh staging directory as `H03.blend`. Run [scene.py](../../scripts/base_human/scene.py) in Blender with `-- polish <stage>` through the same lease and Blender flags as the wrapper. This writes `candidate.blend` and the corresponding `shared/` streams under that directory. Keep the saved library as the starting point for further edits. The wrapper does not reapply the blocking pass.

The comparison switches to H03 when its archived viewer is present and its meshes, durations and bindings match. [Motion checks](../../scripts/base_human/motion_checks.py) measure visible joint origins and approximate torso clearance on the decoded samples. The paired preview uses the compiled capture and thrown poses with a fixture clock. The complete reel includes every move in place.

## Provenance

- The rig, [profile](profile.json), resource lists and native effect hooks come from the [pre-Boris mannequin](../../docs/humanoid-checkpoint.md) at `humanoid-foundation-checkpoint-2026-09-19`. The export reads the matched native donor from the local Remix ROM.
- The initial unarmed movement, attacks, throws and presentation use the project's authored Blender Actions and common action code from the [R44 source](../../docs/throws-r44.md) at `1b9efe934093d9de90225cffc8b4b9c3327feb20`, package Scorpion. No ninja mesh, face, textures, weapon, signature specials or recorded voice were imported. Six mixed motion routes retain their required hidden root track in [roots](roots). The shared rig profile matched exactly.
- [Seed import](../../scripts/base_human/seed.py) records how the library started. [Scene authoring](../../scripts/base_human/scene.py) added planted crouch, hold, rise and salute. [Refinement](../../scripts/base_human/refine.py) reworked the jab chain, forward kicks, descent loops and support foot. Normal builds use the saved library directly. The original mesh, clothing, hair and accessories use no external art.
- Actions are shared at authoring time. Each fighter gets its own local resources in the ROM. A larger roster still needs a fresh memory, save and character-select review.
