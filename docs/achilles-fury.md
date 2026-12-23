# Achilles A07 · Battle fury

December 23, 2026 · [Test ROM](../artifacts/achilles/redesign/fury/A07/ssb64asm_extra.z64) · [Interactive player](../artifacts/achilles/redesign/fury/index.html) · [Taunt comparison](../artifacts/achilles/redesign/fury/comparison.png) · [Blender scene](../artifacts/achilles/redesign/fury/workspace/extra_characters/Achilles/achilles.blend)

Pick **Achilles 0x4D**. This is the base roster plus Achilles. Use a separate **32 KB SRAM** save. The daily full-roster R43 stays on its own 96 KB save.

![Taunt, entrance and three victories at game speed](../artifacts/achilles/redesign/fury/performances.gif)

## One match to try

1. Start a two-player match with Achilles on each side. Watch for a clear landing, the dust at his feet, and a smooth transition into guard without a vehicle, a flash of the previous pose or a change in facing.
2. Tap **L** on the ground from each side. Listen for two quick knocks and a heavier third one. Try it at close range and interrupt him during the windup. He should do no damage. Check the clang against other combat sounds, since it uses the same sample as a parry.
3. Win a few rounds. Watch the spear tip, shield face and final pose in the actual results camera. Start another match from results and check both players’ entrances again.

## Performance notes

The [viewer](../artifacts/achilles/redesign/fury/index.html) plays the packed animation data at 60 ticks per second. Drag to rotate or jump to a beat. Enable **Shield audio** to hear the three contacts. The viewer decodes the existing metal strike sample and omits the other game sounds. Particle art, rage color and framing are illustrative. The reel staggers the performances and holds the endings for comparison.

| Action | What to watch |
| --- | --- |
| [War drum](../artifacts/achilles/redesign/fury/trace-0-0.png) · [other side](../artifacts/achilles/redesign/fury/trace-0-1.png) | The shield turns across the chest to meet the shaft. The first two hits bounce. His whole body drops into the third, then the shield opens and the point comes straight out. Lowering the rim and swinging farther outside the helmet kept his eyes visible. |
| [First to the fight](../artifacts/achilles/redesign/fury/trace-1-0.png) | He comes in behind the bronze, skids to a crouch and lifts his head first. The low pause makes the snap back to guard easier to read. |
| [Battle cry](../artifacts/achilles/redesign/fury/trace-2-0.png) | Both arms open as he drives up out of the crouch. The raised chin sells the roar. No new vocal was added. |
| [Who’s next?](../artifacts/achilles/redesign/fury/trace-3-0.png) · [front](../artifacts/achilles/redesign/fury/trace-3-1.png) | A wrist turn outside his shoulder brings the spear around as he steps through. The early version spun edge-on. Angling the arc makes it more legible from the front. Check the final point for foreshortening. |
| [Claim the ground](../artifacts/achilles/redesign/fury/trace-4-0.png) | He plants the spear butt and rises past the shaft. Keeping that point fixed gives the shield lift weight and lets the winged emblem fill the pose. |

## What the offline checks cover

- [A07](../artifacts/achilles/redesign/fury/A07/build.json) has SHA-256 `0ea868d8ddd0812a7ff3f69f9e58e08398bd3e51cb4fe2ebaf66b958b081f3b6`. The 118 matched package files, scene, rig, profile, bindings and scripts are preserved on `codex/achilles-a07` from `codex/achilles-a06b`. Blender reopened and reproduced all 74 clips. The 68 outside the pass stayed byte-identical.
- [Packed samples](../artifacts/achilles/redesign/fury/parity.json) agree with the authored motions to within 2.42 native units per axis. [Join distances](../artifacts/achilles/redesign/fury/seams.json) are under 1.27 units across every displayed vertex at the two guard handoffs, the taunt start and the split entrance. [Clearance](../artifacts/achilles/redesign/fury/clearance.json) measures shaft center to shield vertices. The three strikes land about one shaft radius from the rim. The spear butt stays within four units of its planted position from tick 24 of Win III.
- [Taunt](../artifacts/achilles/redesign/fury/A07/TAUNT.json) runs for 76 ticks with no attacks. The compiled interpreter requests the parry sample and a shield-joint spark at 12, 22 and 40. The last swing gets an extra windup sound on 38. There is no parry state.
- [Left](../artifacts/achilles/redesign/fury/A07/left.json) and [right](../artifacts/achilles/redesign/fury/A07/right.json) ran through the native initializer and entry callbacks. Both reveal on tick 1, change phase at 90 and return to idle at 120 with the original facing and stage anchor. The neutral root detaches cleanly. The initializer also passed five ownership and facing controls.
- The [first](../artifacts/achilles/redesign/fury/A07/WIN_1.json), [second](../artifacts/achilles/redesign/fury/A07/WIN_2.json) and [third](../artifacts/achilles/redesign/fury/A07/WIN_3.json) win animations use menu slots 1, 2 and 3. The native joint player matched the expected transforms on all 25 body joints through 84, 78 and 88 ticks respectively. The clips end in distinct poses.
- [Boot prerequisites](../artifacts/achilles/redesign/fury/A07/boot.json), [allocation](../artifacts/achilles/redesign/fury/A07/heap.json), all motion payloads, [21 movement routes](../artifacts/achilles/redesign/fury/A07/routes.json) and [17 ground routes](../artifacts/achilles/redesign/fury/A07/ground.json) passed. All [354 aerial landing and cancel cases](../artifacts/achilles/redesign/fury/A07/air.json) and the [specials and rage checks](../artifacts/achilles/redesign/fury/A07/specials.json) also passed.

The [viewer check](../artifacts/achilles/redesign/fury/playback.json) ran the five sequences at 1× and ½×. The checks use a CPU fixture with staged resource loading, status setup, display, sound and particle services. Jack’s emulator and hardware checks remain open, including actual camera, audio mix, player interaction, results selection, repeat rounds and saves. Selection, loss, reactions, respawn, movement, attacks and throws did not receive a new artistic review in A07.

## Rebuild

Use the frozen R43 tree and verified A06b package. Run each job from the root with the locked environment and one shared heavy-resource lease per job. Script paths below are relative to `scripts/achilles`.

1. Run `ground/stage.py stage --fury`. Use Blender 5.2 in background mode with two threads and `specials/animate.py -- fury`, then reopen with `-- fury repeat`.
2. Run `fury/bind.py` and `ground/stage.py A07 --fury`.
3. Run `fury/verify.py A07`, `ground/verify.py A07 full --fury`, `air/verify_air.py A07 --fury` and `specials/runtime_check.py A07 --fury`.
4. Run `fury/review.py`, Node with `fury/playback.cjs --play --review --film` and then `fury/film.py`.
