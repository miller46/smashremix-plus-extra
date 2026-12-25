# Dennis Rodman • Phase 1

[Continue to Phase 2](rodman-rebound.md) for the revised basketball actions and missed-dunk test. P3 remains the control.

**December 25 · P3** · [Play the 62.5 MiB ROM](../artifacts/rodman/foundation/P3/RODMAN-P3-SRAM32.z64) · [Watch all ten actions](../artifacts/rodman/foundation/P3/index.html) · [Compare the stances](../artifacts/rodman/foundation/P3/compare.png)

**Keep this body for the next test.** In profile the old idle collapses into a single vertical line. The older V7 study bends the knees, but the feet overlap. P3 keeps daylight between the legs, shifts weight across planted shoes and reaches toward the opponent. The guard still reads in [silhouette](../artifacts/rodman/foundation/P3/shadow.png). The next decision depends on how it feels to move one step and stop.

## One match

Cold boot P3 in Project64 with 8 MB RDRAM and a fresh **SRAM32** save. Leave the R48 SRAM96 save separate. Put DK on P1. On P2 choose the green-haired portrait in the single bonus slot, **0x4D**. Play Dream Land and then swap ports.

1. Check the portrait, raised hand on selection and first controllable pose after spawning. Can you read the defender without a ball?
2. Tilt the stick gently, stop, then walk the other way. Hold down for two seconds and release. Watch for a skating heel, a foot popping into place or an abrupt change in shoulder height.
3. Tap A three times. Try the chest pass, box-out and rising dunk. Check that the hand lets go, the ball clears and he returns to guard after landing. Rematch once.

## What changed

P3 adapts the supplied [Rodman scene](../extra_characters/Rodman/rodman.blend) and the project's [existing arcade-derived art](rodman-visual-correction.md). It preserves the 26-joint rig, the original 21 editable actions and the basketball. The refit changes the shoulder line, trunk and leg proportions, adds palm and thumb shapes, wrist tape and white high-tops, and provides a [dedicated portrait](../extra_characters/_RodmanFoundation/Rodman/portrait.png). No new cartridge extraction or second fighter slot was needed.

The [matched package](../extra_characters/_RodmanFoundation/README.md) has 31 source actions and 21 active custom clips. Its ten new clips replace idle and add three walk speeds, the standing turn, crouch entry, hold and rise, plus waiting and picked poses. The previous 11 non-idle clips and the thrown ball are byte-identical. Only the address of the held display changed in the generated ball commands. The R46 and R48 Rodman inputs match across all 63 files. R48 remains the full-roster pick.

## Motion review

Use **Phase 1 · play all** in the viewer. The [side sequence](../artifacts/rodman/foundation/P3/motion-sequence.png) samples the 60-tick playback at roughly 100 ms intervals. The viewer shows the actual packed geometry and decoded poses. Its cuts between clips omit game blending and stage movement.

| Group | Judgment |
| --- | --- |
| [Idle and stance](../artifacts/rodman/foundation/P3/stance.png) | The lead arm and bent knees sell defense at small size. The upper arms still look faceted up close. |
| [Selection, crouch and turn](../artifacts/rodman/foundation/P3/defense.png) | The tall selection posture and quick hand raise distinguish picking him from playing him. The held guard is wider and lower. The turn compresses into the knees. The game supplies the facing change. |
| [Walk speeds](../artifacts/rodman/foundation/P3/stride.png) | The step length and arm swing build with speed. The hands come down and the feet narrow during the walk. A quick stop into the wider guard is the transition most worth checking on a controller. |
| [Ball contact](../artifacts/rodman/foundation/P3/contact.png) | The ball is still visible in the pass, dunk and box-out samples. The pass still favors one hand. The dunk reaches up before the release. Both deserve their own acting pass. |

The rest of the fighting kit has no new artistic sign-off. Running turns, braking, regular jumps and falls, inherited attacks, throws, damage, entrance and results remain outside this pass. No new rebound rule, palette, announcer or sound work. Live spawn, foot travel, interrupts, hit contact, menu timing and two-controller play still need Project64 or hardware observation.

## Offline evidence

- [Build](../artifacts/rodman/foundation/P3/build.json) and [boot prerequisites](../artifacts/rodman/foundation/P3/boot.json) passed. ROM SHA256 `d7d2ac2567fbe1c955cd4d9beb095dc3bf3bf1460449d422bb49387e4c7653da`.
- [Compiled checks](../artifacts/rodman/foundation/P3/checks.json) cover all 27 action rows, 21 clip payloads, processed main, model and ball, unchanged movement and weight, select row 4 and the 32×32 portrait at offset `0x312C0`. Native preview relocation kept both models loaded with DK selected first or second.
- [Allocation checks](../artifacts/rodman/foundation/P3/heap.json) measured 10,784 bytes for each animation bank. [Decoded poses](../artifacts/rodman/foundation/P3/motion.json) matched at 15 loop or transition endpoints. For the ten new clips the lowest shoe stayed between −0.38 and +0.70 model units from the floor. These checks cannot measure sliding in a match.
- [Thirteen compiled basketball cases](../artifacts/rodman/foundation/P3/basketball.log) passed, including release timing, jump consumption, interruption, reflection and hand restoration. [Reopening the scene](../artifacts/rodman/foundation/P3b/verify.log) reproduced all 26 exported resources. The viewer also passed playback and camera checks across 21 clips.

Continue from [the original plan](rodman-plan.md) after the first-step test. Fix any visible foot slide or stop first. Keep the proposed rebound mechanic optional.
