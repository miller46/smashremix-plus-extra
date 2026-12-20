# Scorpion and Sub-Zero body study

[Compare to R42 and rotate](../artifacts/n43/index.html) · [Matching profiles](../artifacts/n43/comparison.png) · [Step and crouch](../artifacts/n43/cycle.png) · [Scorpion source scene](../artifacts/n43/Scorpion.blend) · [Sub-Zero source scene](../artifacts/n43/SubZero.blend)

December 19, 2026. Jack requested a clean restart after the R42 match screenshot showed a separation under the hood and an angular step from belt to thigh. The new work lives in [scripts/ninja_rebuild](../scripts/ninja_rebuild). The playable fighters, move logic, animations and daily ROM remain at R42.

## What the models use

The supplied [MK4 N64 Scorpion OBJ](../extra_characters/Scorpion/source/mk4/Scorpion.obj) and MTL pass the source reader's SHA-256 checks. The source includes 24 diffuse maps and a baked fighting pose. It contains no neutral rig or animation tracks. Both older fighters used that posed body. See the [original and fitted reference views](../artifacts/ninja-pose-r40/reference.png) and [R42 profiles](../artifacts/n42/view/profile.png).

The new mesh keeps the source face, hood, mask and fists, reoriented to level the eyes and align the wrists. Both fists come from the same source hand, mirrored for symmetry. The rest of the body is newly modeled in neutral coordinates with overlapping rigid sections, a collar under the hood, hip sockets inside the trousers, and a separate belt and sash. It uses the supplied textures. Sub-Zero uses the existing blue adaptation and the separately supplied Klassic Sub-Zero model as a proportion reference. No mobile geometry was imported.

The rig retains the 26 named joint roles and hierarchy. The bind offsets, limb lengths, item socket positions and root height differ. The accessory joint drives the sash in this study. Both scenes include packed textures and four actions. Open the Action Editor with the armature selected. The time range initially covers the idle. Use frames 1–96 for standing, 1–88 for idle, 1–54 for walking and 1–66 for crouching.

## Visual review

- Standing shows the arm length and head position with hands lowered. It is a relaxed check pose. Character select acting remains open.
- Idle keeps the rear fist clear of the mask. The side view has a continuous collar and a smoother waist into the rear thigh. Hiding the arms makes the profile easier to judge. Scorpion reaches further. Sub-Zero has a slightly tighter stance.
- Walk and crouch test the new knees and hips. The walk is in place and the deep crouch compresses the rear shin sharply against the thigh. Treat those as articulation tests. The neutral-to-guard transition, game movement speed, costume clipping during attacks and all other moves are unreviewed.
- The viewer uses software rasterization and fixed orthographic scale. The R42 comparison uses previously decoded R42 geometry and motion. This is an offline comparison. No Project64, hardware or performance result is implied.

[Pose checks](../artifacts/n43/checks.json) cover fixed segment lengths, knee direction, vertical overlap at the neck, foot contact and loop endpoints. [Blender checks](../artifacts/n43/blender-check.json) compare the deformed vertices against the study across all 608 frames. Both scenes were reopened to check packed images, actions, rig and triangle count.

The final study has 667 vertices and 1,184 triangles before any game export or tile splits. R42 has 741 packed triangles. Check the body shape first. Next, test a scoped Scorpion export with the new bind, item sockets, hurtboxes and a small set of retargeted actions. Measure the packed cost before extending it to the entire library or both fighters. R42 remains the fallback.

## Reproduce locally

Run from the checkout root with the existing locked environment, Node and Blender 5.2. Set `BLENDER_EXE` for a different local Blender path. The optional R42 comparison reads the hash-checked copy of `artifacts/n42/view/index.html`. Without that file, the viewer shows the two fresh bodies alone.

```powershell
./.venv/Scripts/python.exe -B scripts/heavy_resource.py --task "Ninja body study" --timeout 2700 -- ./.venv/Scripts/python.exe -B -u scripts/ninja_rebuild/study.py --blend
```

The script regenerates the review files under `artifacts/n43`. Save hand edits under another filename before regenerating the Blender scenes. Use `--quick` alone for the four pose checks and stills. Generated scenes and evidence stay local.
