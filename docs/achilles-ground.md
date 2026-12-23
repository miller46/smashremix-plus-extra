# Achilles A04 · Ground attacks

December 23, 2026 · [Test ROM](../artifacts/achilles/redesign/ground/A04/ssb64asm_extra.z64) · [Motion viewer](../artifacts/achilles/redesign/ground/index.html) · [A03 and A04](../artifacts/achilles/redesign/ground/comparison.png) · [Editable scene](../artifacts/achilles/redesign/ground/workspace/extra_characters/Achilles/achilles.blend)

Pick **Achilles 0x4D**. This build adds Achilles alone to the base roster. Keep a separate 32 KB SRAM save. The full-roster R43 pick still uses its own 96 KB save.

![Eight ground attacks, staggered at half speed](../artifacts/achilles/redesign/ground/attacks.gif)

The gold line marks contact frames. Pause the viewer to switch attacks directly to first contact. Use **Go to contact** again to see the second strike of the jab or down smash. Rotate the fighter to see how far the foot extends past the shin.

## One match to try

- Tap A at close range, then tap twice. Check that the second strike catches both a short opponent and one already at high damage. Can they escape between hits?
- Start a dash from both directions. Hit a shield, miss, then try the edge. Watch for sliding feet while he brakes and check how easily a missed charge can be punished.
- Aim up and down with forward tilt and forward smash. Compare the spear’s reach with the kick. Try the outer sole against someone near the ledge. If charged smashes are enabled, hold the attack through the raised knee.
- Jump over up tilt, land on up smash and roll behind down smash. Try two Achilles at different damage levels and play through a second round. Check the pulse, hit flashes and frame rate.

## Attack timing

Ticks start at zero, with 60 ticks per second. Both window endpoints are active. Powers assume a fresh, uncharged strike at zero rage. Each forward attack has five separate aim directions.

| Input | Motion | Contact ticks | Duration | Damage |
| --- | --- | --- | --- | --- |
| A | Short shield punch | 2–4 | 14 | 3 |
| A again | Low stab rising through the opening | 3–5 after the switch | 17 | 7 tip, 5 shaft |
| Running A | Shield-first leap and braking step | 5–12 | 40 | 12 |
| Forward tilt | Spear point at five heights | 4–6 | 19 | 10 tip, 6 shaft |
| Up tilt | Shield hook over the crest | 4–9 | 21 | 9 |
| Down tilt | Low spear flick to lift a grounded opponent | 4–7 | 18 | 8 tip, 5 shaft |
| Forward smash | Plant the back foot, chamber the knee and drive the sole out | 9–12 | 31 | 19 foot, 13 shin |
| Up smash | Sweep the point from low in front to behind the helmet | 8–14 | 32 | 17 tip, 12 shaft |
| Down smash | Shield slam in front and reverse spear thrust behind | 8–10 and 16–19 | 37 | 14 shield, 15 rear tip, 11 shaft |

The jab can link on tick 6. Holding A alone ends with the shield punch. A second tap starts the spear from the exact recoil pose. Only Down B reflects projectiles. The dash uses the original 40-tick movement curve under the new body motion. Optional smash holds occur at ticks 5, 4 and 4 for forward, up and down. At maximum rage a fresh, uncharged kick deals 25 at the foot. A fully charged one deals 36 with the option on.

## Motion review

The local player ran the 17 preview choices at 1× with two cycles of each default. The [spear view](../artifacts/achilles/redesign/ground/spear.png), [shield view](../artifacts/achilles/redesign/ground/shield.png), continuous strips below and same-scale A03 comparison informed this offline review. The GIF runs at half speed. The silent preview follows the actor and illustrates trails, lights, dust and charge effects.

| Group | Artistic verdict and open checks |
| --- | --- |
| [Jab](../artifacts/achilles/redesign/ground/trace-0.png) and [dash](../artifacts/achilles/redesign/ground/trace-1.png) | The short rim punch retracts cleanly into the stab. A lifted spear and trailing leg separate the running bash from the quick check. He settles before the last bit of travel ends. Check braking against a fixed stage and confirm the real two-player jab connection. |
| [Forward](../artifacts/achilles/redesign/ground/trace-2.png), [up](../artifacts/achilles/redesign/ground/trace-3.png) and [down](../artifacts/achilles/redesign/ground/trace-4.png) tilts | The overhead disc separates the short launcher from the long spear sweep. The kneeling flick stays clear of the floor. Adjacent forward angles are subtle from the shield side. |
| [Kick](../artifacts/achilles/redesign/ground/trace-5.png), [overhead](../artifacts/achilles/redesign/ground/trace-6.png) and [two-sided](../artifacts/achilles/redesign/ground/trace-7.png) smashes | Straightening the lead leg and drawing the shaft behind the helmet improved the kick. The shield lands first in down smash and the weapon then clears the back shoulder. Check actual launch directions and whether the kick’s short reach justifies its power. |

The other 52 animations match A03 byte for byte. See [movement](achilles-motion-a02.md) and [specials](achilles-specials.md) for earlier coverage. Aerial attacks, throws, reactions, ledge, entrance, selection and results motions were outside this review. No emulator, two-player or hardware result has been observed for A04.

## Verification and source

- The [build receipt](../artifacts/achilles/redesign/ground/A04/build.json) records 113 matched package files. The ROM SHA-256 is `20dd6cd1fdb6dcdea704e247bb9e1c8bff87be93fed0ec68048682deb3b4e4be`. The complete A04 package is preserved on `codex/achilles-a04` from the A03 checkpoint.
- Reopening and exporting the Blender scene twice reproduced all 69 motions. [Packed vertex checks](../artifacts/achilles/redesign/ground/parity.json) found less than two native units of axis error across the new attacks. [Entry and exit checks](../artifacts/achilles/redesign/ground/transitions.json) stayed within 1.27 units for the reference run frame, early jab link and guard.
- The compiled ROM passed [boot prerequisites](../artifacts/achilles/redesign/ground/A04/boot.json), [allocation](../artifacts/achilles/redesign/ground/A04/heap.json), 69 motion payloads, [21 movement routes](../artifacts/achilles/redesign/ground/A04/routes.json) and [17 ground routes](../artifacts/achilles/redesign/ground/A04/ground.json). Native tests exercised contact clocks, sound and graphics requests, jab inputs, charge holds and the dash’s hidden movement track in both directions. The carrier matches A03 and travels 1,194 world units at default size on a simulated flat floor. [Specials and rage](../artifacts/achilles/redesign/ground/A04/specials.json) passed again in A04. The fixture supplies game services such as loading, terrain and device output.
- [Source recipe](../scripts/achilles/ground) uses the frozen R43 and A03 inputs. In a fresh output tree run each job under the shared heavy-resource lease with the locked environment. Use `stage.py stage`, Blender 5.2 in background mode with two threads and `../specials/animate.py -- ground`, then the same Blender command with `-- ground repeat`. Run `install.py`, `stage.py A04`, `verify.py A04 full`, `../specials/runtime_check.py A04 --ground`, `review.py`, Node with `playback.cjs --play --film` and `film.py`. Keep the matched scene, rig, bindings and exports together.
