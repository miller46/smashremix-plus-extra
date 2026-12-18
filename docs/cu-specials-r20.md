# Cú at the ford · R20

[Play the full roster](../Playtest/EXTRA29-20261216R20-CU-FORD-SRAM96.z64) · [Motion comparison](../artifacts/cu-r20/review/R20-Motion.gif) · [Contact poses](../artifacts/cu-r20/review/R20-Poses.png) · [R19 control timings](cu-specials-r19.md)

Pick Cú at **0x54**. Bomberman stays at **0x4F**. Use SRAM96 and Start Game / STD on EverDrive-64 PRO.

## What to try

- **Down B first.** Stand one step from the lip, facing inward, then outward. Try the same input on an uphill and a downhill section. Look for a successful summon with room to ride, a dismount when Cú leaves the ground and a stop in front of a wall. Watch the wheel and hoof line on steeper ramps.
- **Tap B.** The back leg takes the weight, the front knee comes up, then the hip leads the hand. Look for his shield to pull back to his cheek as he steps. Check both facings at normal speed. The guarded posture is visual. It grants no block or armor.
- **Hold B.** Compare the quick release with a release after the existing tip spark. Blue-green bands gather on the quick and charged thrusts, including misses. The charged release opens a wider crest. Check both moves against a short and a tall fighter, then land during a charge.
- **Up B.** Try from the floor, then from below the ledge. His right hand draws back and down before he sweeps and follows through past vertical. Judge whether he still reaches the platform on time. Try getting interrupted and check the next attack after landing.

## Jack’s R19 report and changes

Jack liked the three specials and called out quiet legs and shield movement, weak visual separation from future A attacks, a stiff upward sweep and trouble starting Down B on slopes and ledges. R20 keeps the R19 button mappings, phase durations, damage, charge threshold and launch physics. The new poses move the existing hand-bound hit volumes. Reach and contact positions can therefore differ.

The side views show a planted rear boot and a visible step on both releases. The shield now closes the gap to his face. In the ROM, the tap tip reaches about 735 units from the origin and the full lunge about 828, compared with 677 and 777 in R19. The upswing rolls past the crown and finishes behind him. This is positional reach before fighter scaling, stage motion and hit radius.

The ten new Blender actions use the saved R19 skeleton and replace only the bound Neutral B and Up B motion packets. The R19 actions remain in the scene. The fitted guard, chariot, hurley, tilt and fall and landing motion bytes are preserved. The display callback temporarily draws a composite of the original hand, spear and colored geometry. The small glimmer, two crossing bands and crest are separate native display lists. They use the space freed by retiring the unused sword display. The source sword stays in the Blender file.

R19 asked for floor support under three points spanning the team and compared heights to a narrow horizontal band at the rider. The leading point could overhang by hundreds of units, even when Cú was firmly planted. R20 projects under the rider once, keeps the vertical tolerance and tests both wall directions at six heights along the ground tangent. Existing ground movement and the native map callback govern departure. The vehicle may overhang an edge. Its three gallop poses have no independent leg suspension, so some wheel or hoof clipping remains possible on steep or changing slopes. Starting Down B in midair still gives the short failed mount.

## Evidence and limits

- Full ROM SHA-256 `5d86a7ed4de76f3efa5973af4e9a1b1cc26ea9b4e7340e6a71a01e3a8afeae84`. Scoped ROM SHA-256 `c87119d354b7c8e2145da7b14afdff156ca4edc0afd024156945eaf37197b644`.
- [Special checks](../artifacts/cu-r20/candidate/specials.json) cover the six compiled input loads, charge and early release, hand geometry and hit timing, floor projection, wall checks, display restoration, interruptions, motion and launch. Both builds passed 14 tests. The paired [R19 and R20 terrain checks](../artifacts/cu-r20/candidate/terrain-comparison.json) exercise the same signed floor-line fixtures on both ROMs. R19 rejected the 12 overhang and slope cases and passed the two flat controls. R20 rode in all 14. The harness verifies each slope against the native projector at three points before trying the move. Native floor projection and ground transfer execute. The fixture supplies the landing, wall and stage callback boundaries.
- [Full qualification](../artifacts/cu-r20/candidate/qualification.json) includes boot prerequisites, 126 fighters in the motion allocation audit, the translation guard, 23 Bomberman callback tests and 79 CSS, Tag Team and SRAM checks. All 199 Bomberman motion packets match. All 8,357 resource IDs and dependency lists remain in place.
- The fixed-origin comparison uses the ROM geometry and animation data for both sides of Neutral B and for grounded and airborne ascent. It includes the native braid geometry. Engine effects such as the charge spark, stage travel, controller response, audio and actual opponent contact need a match. Review also covers the [airborne thrusts](../artifacts/cu-r20/review/aerials.png). The unchanged gallop, landing, inherited locomotion, normals, grabs, throws, damage states, menus and results received no new animation pass. Live R20 acceptance remains open.

## Matched source

The local branch `codex/cu-chulainn-r20` builds on R19 commit `de015cb0`. The matched workspace is `artifacts/cu-r20/workspace`. The shared working copy contains separate experimental fighter files. Keep them separate from this release.

Use the locked interpreter and one heavy-resource lease per job with two threads. From the R20 checkpoint, the scripts under `scripts/cu_chulainn/r20` use the frozen R19 workspace, R19 candidate and R17 Bomberman receipts. Keep the original evidence and use a fresh artifact destination. Run `stage.py`, then `build.py scoped candidate`, then `verify.py`. To regenerate the actor between staging and assembly, run `bake.py` with Blender 5.2 and the archived R18 donor pair, then `package.py`. The hand-space effect is built on export in `ulster_magic.py`. Review the decoded packets after any change.

