# Scorpion and Sub-Zero | R42

[Full roster](../Playtest/EXTRA29-20261219R42-NINJAS-SRAM96.z64) | [Before and after](../artifacts/n42/view/before-after.png) | [Interactive comparison](../artifacts/n42/view/index.html) | [Both profiles with the arms hidden](../artifacts/n42/view/profile.png)

Pick **Scorpion 0x64** and **Sub-Zero 0x67** on the flat middle of Dream Land. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**. R41 and R42 use the same save identity. Keep older saves separate.

Let each fighter stand on both sides of the screen. Check the line from the lower back through the belt to the upper leg. Can you see both fists and tell which elbow belongs to each hand? Take a step, stop, then throw one jab and release. Check for a jump at the shoulders, hip or heel on the way back to idle.

## What changed

Jack still saw an exaggerated rear silhouette on both fighters in R41. The [R41 profile study](../artifacts/ninja-pose-r41/profile.png) shows the rear edge of the rigid upper leg extending past the back of the belt. Front view also concealed the overlap between the lead upper arm and the rear forearm.

This pass adds depth behind the belt, carries it into the lower back and rounds the back of the upper thighs. The correction lives in both Blender meshes, with a reversible record of the fitted vertex positions. The rig, joint pivots, faces, UVs, textures and material commands are preserved. All actions use the fitted body. Only the two match idle animations changed. The standing selection pose remains deliberately plain.

The resting guard sits higher, with the hips more level. The rear hand comes forward and the elbows open. Scorpion reaches a little farther with the leading arm. Sub-Zero has a narrower step and holds the lead hand closer. Arm lengths are unchanged. Wrist orientation follows each forearm.

## How to inspect it

The [viewer](../artifacts/n42/view/index.html) plays the decoded ROM motion at 60 ticks per second. Drag to rotate all four figures together. Use **Hide arms** to see the back, then **Show joints** with the arms visible to check the guard. The [animation preview](../artifacts/n42/view/standing.gif) shows selection and idle. The viewer uses a fixed camera, with no ground travel or game blending.

[Measured profiles and motion routes](../artifacts/n42/view/review.json)

| Fighter | Version | Thigh past waist | Rear forearm clearance | Rear elbow angle |
| --- | --- | ---: | ---: | ---: |
| Scorpion | R41 | 34.5 to 35.8 | -3.3 to -0.6 | 59 to 60 degrees |
| Scorpion | R42 | -0.04 to 1.34 | 9.6 to 12.2 | 73 to 74 degrees |
| Sub-Zero | R41 | 33.6 to 34.8 | 2.5 to 3.7 | 59 to 60 degrees |
| Sub-Zero | R42 | -1.16 to 0.17 | 15.7 to 18.8 | 73 to 74 degrees |

These distances are projections along the direction the fighter faces, measured in model units across the complete decoded idle. A positive hip measurement means the rear edge of the thigh extends past the rear edge of the pelvis. Forearm clearance measures how far the rear forearm reaches past the lead biceps in profile. Neither measure can establish aesthetic acceptance.

## Offline coverage

Two complete idle loops were measured across all 275 Scorpion ticks and 60 Sub-Zero ticks. The visual review focused on those two clips, both selection states and the walk transition. Other actions only received the listed spot checks. The two packages have 120 action files in all.

| Action | Review | Verdict |
| --- | --- | --- |
| [Idle](../artifacts/n42/view/idle.png) | R41 and R42 at matched scale, both sides, with and without arms | Acceptable offline. The belt no longer stands in front of a pronounced shelf. Both fists are visible in profile. Part of the far elbow still passes behind the nearer arm. |
| [Select](../artifacts/n42/screens/confirmation.png) | [Waiting](../artifacts/n42/screens/waiting.png) and confirmed on the paired offline VS preview | Acceptable offline as a neutral posture. Both keep the R41 arm pose. More expressive selection acting remains open. |
| [Idle to walk and back](../artifacts/n42/view/step.png) | R42 local poses with direct cuts | Needs live review. Stride still lowers the hips and changes shoulder and hand angles. The walk action is unchanged. |
| [Jump squat, forward tilt, grab, run, fall, heavy landing](../artifacts/n42/view/poses.png) | R41 and R42 stills, same action ticks | No obvious new hip seam in the sampled frames. Full motion and gameplay interactions unreviewed. |
| Remaining actions | No new visual pass | Unreviewed. |

The paired selection captures use the native VS routine and an isolated GLideN64 display-list replay. Both preview actors reach the confirmed state after turning. The fixture leaves the player labels inactive. The idle and step views are offline projections of the mesh and animation data.

## Source and build evidence

- [Fitted source and export](../scripts/ninja_gait_fit.py) | [Idle posing](../scripts/ninja_gait_standing.py) | [Tests](../tests/test_ninja_standing.py). The fit changes 93 native vertex records per fighter, counting duplicated texture seams. The Blender export checks the quantized positions against the rigid mesh and rewrites the matching XYZ entries. Undoing those entries must recover the exact R41 body.
- [Scorpion](../artifacts/n42/Scorpion/build.json) | [Sub-Zero](../artifacts/n42/SubZero/build.json) | [Full roster](../artifacts/n42/candidate/build.json) | [Resource comparison](../artifacts/n42/candidate/comparison.json). Only two character models and two idle files changed among 8,385 native resources. File IDs, dependencies and the SRAM96 identity are unchanged.
- [Offline qualification](../artifacts/n42/candidate/qualification.json) covers 22 focused tests and 81 roster tests, boot, 126 memory records, four Tag Team scenarios and the existing static Hyrule Castle checks. [Scorpion replay](../artifacts/n42/Scorpion-repeat.json) and [Sub-Zero replay](../artifacts/n42/SubZero-repeat.json) regenerate both fitted models and all 120 animation files from the matched packages. Source checkpoint on `codex/ninjas-r42`.

The live match camera, slopes, control transitions, Project64 and hardware remain unverified. More elaborate character select acting remains open.

ROM SHA-256 `dda5c0e056b8b0c4f47218cb63ba55b332954995e541920e4b81d6f116f70498`.
