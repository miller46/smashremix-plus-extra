# Cú’s cross · R21

[Play the full roster](../Playtest/EXTRA29-20261216R21-CU-CROSS-SRAM96.z64) · [R20 and R21 in motion](../artifacts/cu-r21/review/R21-Motion.gif) · [Key poses](../artifacts/cu-r21/review/R21-Poses.png) · [Airborne poses](../artifacts/cu-r21/review/aerials.png)

Pick **Cú Chulainn 0x54**. Bomberman stays at **0x4F**. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**.

## During a match

Tap Neutral B facing each way. Look for the shield to come in to his chest as he sits over the right boot. The left boot should stay put. On release he drives onto the left leg and turns the right hip forward. The heel comes up and swings out, then settles before the boot slides home. Try charging until the tip spark. The longer strike carries the same turn farther. Check the short release against a nearby target and the full extension near the limit of its reach.

The guard is part of the pose and grants no block or armor. Grounded footwork is specific to the ground. In the air he draws the shield close and keeps R20’s leg tuck. Try landing in the middle of the hold. The [R20 Down B ledge and slope checks](cu-specials-r20.md) remain open for a live match.

## Animation review

Jack asked for the mechanics of a boxer's cross. The R20 windup lifted the left boot while the rear ankle stayed home. R21 tracks the guard relative to the head and shoulder, shifts the pelvis toward the right boot and turns the rear foot around a point on the toe of the fitted mesh. The right hand still carries the spear, braid and active hit volumes.

The R20 and R21 comparison shows the difference most clearly just before release. In the old pose an open space separates the boss from his chest. In R21 the arm folds in, the elbow stays down and both boots are set before he drives forward. In the middle of the thrust his rear heel has already begun lifting while his spear hand is still behind his shoulder. At full extension the line runs from the right toe through the hip to the weapon. From the shield side his face stays visible. The spear-side view hides part of the tucked shield behind the striking arm, particularly on the quick hit. Recovery puts the heel down before his stance narrows. The air poses keep the original knee tuck under the tighter guard.

The [motion measurements](../artifacts/cu-r21/candidate/specials.json) come from the compiled skeleton and boot triangles before fighter scaling. All distances below are native model units. Across 120 samples, the left boot moved at most 1.48 from its starting pose. The rear boot slid back 35.0. Its toe moved at most 0.89 during the hold, turn and heel return. Maximum sole height error was 0.89.

| Grounded release | Hip travel forward | Right heel rise | Heel travel outward | Peak spear tip reach |
| --- | ---: | ---: | ---: | ---: |
| Tap | 173.8 | 37.4 | 39.1 | 735.3 |
| Charged | 218.0 | 44.4 | 47.0 | 827.6 |

Tap still hits on release ticks 4–6 and charged on ticks 6–10. The maximum 3D displacement of the active spear tip from R20 on corresponding frames was 3.86 units. Timing, damage, charge threshold, callbacks and magic are preserved.

## Evidence and limits

- [Full qualification](../artifacts/cu-r21/candidate/qualification.json) shows that only the eight Neutral B animation resources changed out of 8,357. IDs and dependency lists stayed in place. R20 Up B, Down B, the character model, 14 other Cú clips and 199 R17 Bomberman clips all match.
- The scoped and full ROMs each passed 14 compiled specials checks. The [same floor cases](../artifacts/cu-r21/candidate/terrain-comparison.json) started the chariot in both directions on the two lips, slopes and flat controls in R20 and R21. The fixtures supply wall, landing and engine callback boundaries. The full roster passed the boot prerequisites, motion allocation checks for 126 fighters, translation checks, 23 Bomberman callback tests and 79 character select, Tag Team and SRAM regression tests.
- The comparison renders use the full ROMs at the same scale with fixed origins, including the temporary hand geometry. The foot detail isolates the lower body. Stage movement, particles, hit feel, controller response, interruptions in a match and emulator or hardware behavior need live play. No new visual review of ascent, gallop, normal attacks, generic locomotion, grabs, throws, damage states, menus or results.
- Full SHA-256 `c09df400daf137b79c35083181079f4a76ca7eb70d22662e9132c499aa54dc77`. Scoped SHA-256 `a4cdf5d8300290ba3555480466837b84761768bc6d122daf135d780027953a15`.

## Matched source

The local branch `codex/cu-chulainn-r21` builds on R20 commit `f298338d`. The editable R20 actions remain in the scene alongside the eight new `CU_CROSS_` actions. `artifacts/cu-r21/workspace` holds the build inputs. Git corrects the UTF-8 heading in the package README and its documentation digest. All compiled inputs match the build receipts. Keep the separate experimental fighter in the shared working copy intact.

Under the locked interpreter and one heavy-resource lease per job, the checkpoint scripts in `scripts/cu_chulainn/r21` use the frozen R20 workspace, R20 candidate and R17 Bomberman receipts. Preserve the current evidence and use a fresh artifact destination. Run `stage.py`, `build.py scoped candidate` and `verify.py`. To regenerate motion between staging and assembly, run `bake.py` with Blender 5.2 and the R18 donor pair, then `package.py`.
