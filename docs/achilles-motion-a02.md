# Achilles · A02 movement pass

December 22, 2026 · [Play A02](../artifacts/achilles/redesign/motion/A02/ssb64asm_extra.z64) · [Motion player](../artifacts/achilles/redesign/motion/index.html) · [Original and new guards](../artifacts/achilles/redesign/motion/comparison.png) · [Editable scene](../artifacts/achilles/redesign/motion/workspace/extra_characters/Achilles/achilles.blend)

Pick **Achilles 0x4D**. A02 adds Achilles alone to the Remix base roster. Keep its legacy 32 KB SRAM save separate from the R43 full-roster SRAM96 save. The original R43 fighter is still available in [the full build](boris-r43.md).

![Guard, walk, run, jump, controlled descent and recovery fall at half speed](../artifacts/achilles/redesign/motion/movement.gif)

The six-panel loop plays at half speed. The player starts at normal speed and lets you drag to rotate. Use **Flat colours** for unlit palette values. The viewer illustrates travel, lighting and colour changes. The engine determines velocity, airtime, facing changes, backflips and control.

## One short match

1. Face both ways on flat ground. Let the shield feint play, ease through three walk speeds, then dash, brake and reverse. Watch for sliding feet, a sudden change of height, and the spear crossing his eyes.
2. Compare a normal jump, double jump and Up B from a platform. Watch which way the spear points, how low the shield hangs, and when he can act again. Try the same sequence with the shield facing the camera.
3. Pick a second Achilles. Check the frame rate and how far the spear, shield reflection and grab reach. Confirm that both players can finish and start another match.

## What changed

Jack picked **13**, the winged spear with a Greek key. The inlays follow the convex dish. The body, armour and weapons are original geometry. Both props stay attached to their hands. The R43 README, old texture files and acquisition notice retained in the isolated package describe the previous model. A02 uses the vertex colours in the new scene.

The 26-joint rig has new proportions, the original item sockets and a moving pelvis under a fixed root. All 60 actions were exported together. The attack clocks, action callbacks and movement physics remain in place. Contact spheres for the longer spear and larger shield were regenerated, so reach changes. R43's stepped rage behaviour remains in this ROM. The proposed continuous colour and damage curve and faster gameplay tuning are separate work.

## Motion review

The 20 new clips cover 21 action routes because both jump starts share one body clip. The [ground](../artifacts/achilles/redesign/motion/ground.png), [air](../artifacts/achilles/redesign/motion/air.png), [opposite side](../artifacts/achilles/redesign/motion/air-shield.png) and [transitions](../artifacts/achilles/redesign/motion/connections.png) use the packed triangles and animation tracks. The five main sequences ran twice each at 1× in the local browser. Continuous frame strips and close views informed the artistic review. No Project64 or hardware footage was available.

| A02 group | Review | Verdict |
| --- | --- | --- |
| Idle and three walks | Full guard and medium cycle, samples of other speeds | Acceptable offline for guard and medium. The forward check and tip motion read in profile. Short and fast steps need in-game stick and floor checks. |
| Dash, run, brake and two turns | Full sprint sequence, both turns sampled | Acceptable offline for sprint and brake. Lifting the shaft exposed his eyes. Lowering the passing ankle reduced the knee snap. The corrected turns carry their rotation on the pelvis. Facing events still need a live check. |
| Squat, four jumps, two ordinary falls, light and heavy landing | Full forward sequence, second jump and heavy landing sampled, back jumps checked as body tracks | Acceptable offline for forward takeoff, the descending guard and light landing. The bent lead leg opens into a clear forward foot. Backward rotation and actual jump cutoffs remain unreviewed in play. |
| Special fall and landing | Full ground Up B into fall, impact and guard. Air Up B exit also checked numerically | Acceptable offline for the fall and low landing. The high spear and trailing shield read differently from the forward guard. The inherited rising thrust still looks stiff before release and needs work on a special-move pass. |
| Other motions | 40 retargeted clips, including both Up B starts | Only the recovery connection was examined for acting. The other 38 actions and inherited presentation, reaction, ledge and combat transitions are unreviewed on this rig. |

## Evidence and checkpoint

The first export lost the turn because the engine locks the root, and the returning grip missed its idle pitch. Use A02. The largest joint-driven vertex discrepancy across all 752 new body samples was 2.20 model units or less per axis before vertex rounding. The forward jump, fall and aerial fall meet exactly. The largest of eight measured endpoint gaps was 1.29 units at the weapon. [Pose checks](../artifacts/achilles/redesign/motion/parity.json)

The build verified the processed model and main resource, 4,687 triangles, all 60 animation payloads, the 21 selected routes, boot integrity and native allocation. The packed model is 166,880 bytes before appender additions. The motion bank needs 12,160 bytes. The larger triangle count warrants a two-player hardware check. [Build](../artifacts/achilles/redesign/motion/A02/build.json) · [Routes](../artifacts/achilles/redesign/motion/A02/routes.json) · [Boot](../artifacts/achilles/redesign/motion/A02/boot.json) · [Allocation](../artifacts/achilles/redesign/motion/A02/heap.json)

ROM SHA256 `614f2331095099765eebf9000da3c71380cdc49ebb0916cfaf5b5a8e992c6153`

The local branch `codex/achilles-a02` holds the matched fighter package on R43. The scene is `achilles.blend` with one action per slot on HumanoidRig. The A01 schema names in the package identify the format shared by both passes. Keep the checked A02 workspace intact. To reproduce in a fresh checkout with the frozen R43 workspace available, run the following steps under the shared lease.

```powershell
$py = ".venv/Scripts/python.exe"
$motion = "scripts/achilles/motion"
& $py -B scripts/heavy_resource.py --task "Stage Achilles" -- $py -B "$motion/build.py" stage
& $py -B scripts/heavy_resource.py --task "Export Achilles" -- "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" --background --factory-startup --threads 2 --python-exit-code 1 --python "$motion/export.py"
& $py -B scripts/heavy_resource.py --task "Check motion" -- $py -B "$motion/check.py"
& $py -B scripts/heavy_resource.py --task "Build Achilles" -- $py -B "$motion/build.py" A02
& $py -B scripts/heavy_resource.py --task "Check Achilles" -- $py -B "$motion/check.py" A02
& $py -B scripts/heavy_resource.py --task "View Achilles" -- $py -B "$motion/review.py"
```
