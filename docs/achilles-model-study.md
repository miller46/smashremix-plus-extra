# Achilles · Model study 01

December 22, 2026 · [Rotate the model](../artifacts/achilles/redesign/model/index.html) · [Side-by-side with R43 and Cú](../artifacts/achilles/redesign/model/comparison.png) · [Blender scene](../artifacts/achilles/redesign/model/Achilles.blend)

![Achilles in bronze with his shield facing the camera and in a full stride at maximum rage](../artifacts/achilles/redesign/model/achilles.png)

Jack chose the spear and shield in the [left-hand design](../artifacts/achilles/redesign/achilles-pursuit.png). Both stay in his hands. In the viewer, try **Guard**, switch sides, then use **Pursuit** and drag damage from 0 to 120%. The crest and bronze turn red while the shield face, skirt and spearhead keep their colours. The poses are independent of the slider.

## What came through

The old idle loses both weapons in profile. The broad rim, high crest and extended lead leg make the new guard recognizable even in the small comparison. The shield side hides the far elbow in pursuit, but you can follow the point above the helmet. The spear side shows the bent arm driving forward. The first guard obscured his mouth and the first greave trim lifted clear of his shin. The revised grip and fitted trim are in the [front and side views](../artifacts/achilles/redesign/model/review.png).

The [R43 comparison](../artifacts/achilles/redesign/model/comparison.png) uses the packed high-detail meshes at idle tick zero and the new guard at the same scale. R43 colours are approximated from vertex colours and texture samples. The new study uses flat colours with preview lighting. Compare silhouettes and spacing here. Final lighting, the game camera and the moving crest still need review.

## Editable source and checks

The [study scripts](../scripts/achilles/study/) build new geometry, colours and poses from the chosen concept. The R43 Achilles profile supplies the joint names and parent order. The joint positions are new. Old clips will need fitting. The original warrior scene, binaries, profile and bindings remain in place.

In Blender, frames 1–5 are Challenge, Guard, Pursuit, Fitting and the bind pose. These are held stills. Use Material Preview and the armature’s Rage property to inspect both colour sets. The [saved-scene check](../artifacts/achilles/redesign/model/scene-check.json) reopened the file and compared all 2,952 vertex positions in every pose. Maximum error was below 0.001 model unit. The local viewer passed all four shown poses at four angles, drag, zoom, damage and a narrow window.

The full study has 4,503 triangles with equipment. Cú has 4,302 in his packed R43 idle. Check native display lists, face winding, material cost, weapon sockets, hit geometry and memory before adopting this rig. Then author the first step, sprint and reversal. No motion, runtime rage, ROM, Project64 or N64 results for the redesign yet. [R43](boris-r43.md) remains the playable build.

## Reproduce

Run from the checkout root with the matched R43 workspace and locked dependencies. Save any hand edits separately before regenerating the study. The two commands replace the local study outputs only.

```powershell
.venv/Scripts/python.exe -B scripts/heavy_resource.py --task "Achilles scene" -- "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" --background --factory-startup --threads 2 --python-exit-code 1 --python scripts/achilles/study/scene.py
.venv/Scripts/python.exe -B scripts/heavy_resource.py --task "Achilles views" -- .venv/Scripts/python.exe -B scripts/achilles/study/view.py --ref
```
