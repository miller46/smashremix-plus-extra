# Achilles A06b · Grab and throws

December 23, 2026 · [Test ROM](../artifacts/achilles/redesign/throws/A06b/ssb64asm_extra.z64) · [Paired viewer](../artifacts/achilles/redesign/throws/index.html) · [A05 and A06b](../artifacts/achilles/redesign/throws/comparison.png) · [Blender scene](../artifacts/achilles/redesign/throws/workspace/extra_characters/Achilles/achilles.blend)

Pick **Achilles 0x4D**. This build adds Achilles alone to the base roster. Use a separate **32 KB SRAM** save. Keep the full-roster R43 save at 96 KB.

![Grab, forward drive and overhead back throw at half speed](../artifacts/achilles/redesign/throws/throws.gif)

He catches with the shield turned in on the far side of the opponent. His spear hand snaps down and closes the shaft across the near hip. The blade stays well past them. Neither hand opens and neither weapon disappears. The shield rim makes the catch. The shaft is part of the hold and does no separate damage.

## One match to try

- Grab a short opponent and then a heavy one. Try touching, a step away and just out of range. Watch the opponent’s feet, especially on a slope, and check how soon a missed grab can be punished.
- Tap A from the hold, flick forward, then try a fresh back input. Also let the hold run out. Test facing each way near the ledge. Watch for an abrupt turn or jump between the hold and release.
- Try two Achilles with one at 120%. Look at the spear and shield overlap, launch angles and real damage. Interrupt the catch from the side with a third fighter if available. Check that everyone can move afterward and on the next stock.

## Controls and timing

Ticks start at zero and run at 60 Hz. First-pass power and angles are adjustable. Damage is for a fresh throw before staling.

| Action | What to watch | Timing | Base → full rage |
| --- | --- | --- | --- |
| Grab | The shield turns inward as he lunges | Active 4–7, miss ends at 20 | No damage |
| Pull and hold | The spear comes down as he reels them in | 8-tick pull, up to 60 ticks held | No damage |
| Forward · Shield drive | He raises the spear and steps through the opponent with the shield | Release 9, ends 24, 30° | 11% → 15% |
| Back · Over the crest | Legs straighten under the shield and the opponent tumbles over his head | Release 12, ends 29, 54° | 14% → 19% |

The game has forward and back throws. A fresh horizontal stick input chooses the direction. A button throw or timeout sends the opponent forward. There is no pummel. GrabWait keeps the final pull pose. The matching GRAB_WAIT clip shows that pose in the scene.

## Paired motion review

The viewer uses A06b’s packed fighter poses, sampled CapturePulled and Thrown2 motion and the measured grab and throw transforms. Blue distinguishes the second player. Toggle **P2 gear** to restore their weapons. Turn on **Contact** to see the shield search radius and then the carried point. **Next beat** advances to the catch, lock, hold, load or release. The opening spacing, flash and flight after release are illustrative. This silent preview follows the action closely, so the opponent can leave the frame after release.

The local player ran two full cycles at 1× for a miss, both catch timings into a timeout, and both catch timings into each directed throw. The loop above runs at half speed. The [first version](../artifacts/achilles/redesign/throws/A06/review/trace-3-0.png) had the opponent snap around on throw entry. [A06b](../artifacts/achilles/redesign/throws/trace-3-0.png) keeps the opponent facing Achilles and brings the start of the throw down to the crouched hold height. The change in the mirror opponent’s carried center is now 6.75 native units, with the same facing on both sides.

| Sequence | Artistic verdict and open checks |
| --- | --- |
| [Reach and miss](../artifacts/achilles/redesign/throws/trace-0-0.png) | The lead foot steps out as the emblem turns toward camera. The heel comes back under him quickly on a miss. Check the range when grabbing out of a run. |
| [Capture and hold](../artifacts/achilles/redesign/throws/trace-1-0.png) · [front](../artifacts/achilles/redesign/throws/trace-1-2.png) · [with weapons](../artifacts/achilles/redesign/throws/trace-1-3.png) | The shaft swings down across the near side as the shield pulls the opponent in. The lock is easiest to read from the spear side. The native hold stays still and the shield can hide the second player’s hands. |
| [Forward](../artifacts/achilles/redesign/throws/trace-2-0.png) · [shield side](../artifacts/achilles/redesign/throws/trace-2-1.png) | The spear clears the thrust, the disc changes from a hook to a striking surface and the trailing foot lifts. The opponent’s arms open abruptly as their native throw pose begins. Check close-range weapon overlap. |
| [Back](../artifacts/achilles/redesign/throws/trace-3-0.png) · [with weapons](../artifacts/achilles/redesign/throws/trace-3-3.png) | The crouch makes the overhead lift read clearly. Raising the spear hand fixed the butt passing below the stage in the initial study. The crest and opposite weapon pass close together in the mirror view. Check real impact and launch near a platform. |

The other 64 animations match A05. Earlier reviews cover [movement](achilles-motion-a02.md), [specials](achilles-specials.md), [ground attacks](achilles-ground.md) and [aerials](achilles-air.md). Reactions outside these paired poses, ledge, entrance, selection and results were outside this pass. No emulator, two-player or hardware result has been observed for this version.

## Verification and source

- The [A06b build](../artifacts/achilles/redesign/throws/A06b/build.json) records 113 matched package files and SHA-256 `ef4feea96f90be382a42511dd6907e5a7344f5283b139befc9a76b4661a76d08`. The source, rig and exports are preserved together on `codex/achilles-a06b` from `codex/achilles-a05`.
- Both Blender exports reproduced the motion set. [Vertex comparison](../artifacts/achilles/redesign/throws/parity.json) found at most 2.59 native units of axis error on the five new clips. The [seam checks](../artifacts/achilles/redesign/throws/seams.json) compare every active tick to the start of the pull, both throw entries and returns to guard. All four catch poses match the start of the pull.
- The [native player](../artifacts/achilles/redesign/throws/A06b/carry.json) checked all 26 tracks on every tick of the four loaded actions. Joint 29 follows the shield position with an independent rotation for the opponent. The original profile and hidden-part hierarchy are unchanged. GrabWait uses the game’s existing hold behavior.
- The [paired CPU tests](../artifacts/achilles/redesign/throws/A06b/grips.json) use compiled input selection and command timing. Twenty throws cover both facings, all four catch ticks, distinct fighter scales, zero, half and full rage, and four mirror cases with [sampled opponent poses](../artifacts/achilles/redesign/throws/A06b/partner.json). The tests check one damage event, direction, cleared ownership, and the request to return to idle. They also cover a miss, button throw, timeout, takeover, interruption and missing release. Opponent contact, terrain, status loading, joint matrix construction, final knockback magnitude, device output and statistics use test fixtures. Actual hit detection and game feel still need playtesting.
- [Boot prerequisites](../artifacts/achilles/redesign/throws/A06b/boot.json), [allocation](../artifacts/achilles/redesign/throws/A06b/heap.json), 69 motion payloads, [21 movement routes](../artifacts/achilles/redesign/throws/A06b/routes.json) and [17 ground routes](../artifacts/achilles/redesign/throws/A06b/ground.json) passed on the revised build. The build also ran the [aerial and landing checks](../artifacts/achilles/redesign/throws/A06b/air.json) and [specials and rage checks](../artifacts/achilles/redesign/throws/A06b/specials.json).

## Rebuilding this pass

Use the [throw scripts](../scripts/achilles/throws) with the frozen R43 tree and verified A05 package. In a fresh output tree run each job from the repository root under its own shared heavy-resource lease. Paths below are relative to `scripts/achilles`. Use the locked Python environment.

1. Run `ground/stage.py stage --throws`. Bake with Blender 5.2 in background mode using two threads and `specials/animate.py -- throws`, then reopen with `-- throws repeat`.
2. Run `throws/bind.py` and `ground/stage.py A06b --throws`.
3. Run `throws/partner.py A06b` before `throws/verify_grips.py A06b`. Check `throws/carry.py A06b`, `ground/verify.py A06b full --throws`, `air/verify_air.py A06b --throws` and `specials/runtime_check.py A06b --throws`.
4. Run `throws/review.py A06b`, Node with `throws/playback.cjs --play --review --film`, then `throws/film.py`.
