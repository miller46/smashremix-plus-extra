# Achilles A05 · Aerials

December 23, 2026 · [Test ROM](../artifacts/achilles/redesign/air/A05/ssb64asm_extra.z64) · [Motion viewer](../artifacts/achilles/redesign/air/index.html) · [A04 and A05 at the same scale](../artifacts/achilles/redesign/air/comparison.png) · [Blender scene](../artifacts/achilles/redesign/air/workspace/extra_characters/Achilles/achilles.blend)

Pick **Achilles 0x4D**. This build adds Achilles alone to the base roster. Use a separate **32 KB SRAM** save. Keep the full-roster R43 save at 96 KB.

![Five aerials at half speed, first in sequence and then landing together](../artifacts/achilles/redesign/air/aerials.gif)

The gold line marks active hits. Pause the viewer and press **Go to contact** twice on fair to compare the shield and spear. Drag to rotate, turn hitboxes on and compare **Landing** with **Z-cancel**. The damage slider shows fresh hits at normal size. Flight paths, lighting and effects are illustrative. The preview is silent.

## One match to try

- Short hop forward into a small opponent, then a tall one. Can the shield pop lead into the thrust at low and high damage? Try drifting through and pulling away. Check the punish on a miss.
- Jump between opponents with nair. Cross over one of them and immediately hit back air. Check that the shield facing forward is harmless during the rear strike.
- Chase a jump with up air and land on a platform partway through the flip. Try all five attacks just above the ground, then repeat with a timed Z. Watch for a snap into the landing and check when you can act again.
- At the ledge, compare the shaft against the very end of down air. Try both at 0% and 120% damage on Achilles. Check actual launch, hit sounds, pulse and frame rate with two Achilles through a second round.

## Timing

Ticks start at zero and run at 60 Hz. Ranges include both ends. Landing within the lag window triggers the listed recovery unless Z-canceled. Outside that window the attack autocancels. The jump, drift, gravity and rage rules carry over from A04.

| Attack | Active ticks | Fresh damage at zero rage | Total ticks | Lag window | Landing ticks |
| --- | --- | --- | --- | --- | --- |
| Nair · Bronze wheel | 3–12 | 9% once per opponent | 23 | 2–15 | 7 |
| Fair · Break and thrust | 4–5 and 9–12 | 3% shield, then 11% point or 7% shaft | 27 | 2–18 | 10 |
| Bair · Blindside | 5–8 | 14% butt or 9% shaft | 24 | 2–15 | 9 |
| Up air · Crescent | 4–10 | 12% point or 8% shaft | 26 | 2–18 | 8 |
| Down air · Plunging point | 7–13 | 16% point or 9% shaft | 32 | 4–22 | 13 |

The shield deals damage during nair and the first hit of fair. Only Down B reflects projectiles. Fair resets the victim list for the second swing. Both hits can register on one opponent, but spacing and knockback need live testing. Down air sends the tip straight down at 270° and the shaft up at 68°. At 120% rage the fresh tip deals 21%. There is no forced dive or bounce.

## Motion review

The [source study](../artifacts/achilles/redesign/air/study.png), packed [spear view](../artifacts/achilles/redesign/air/spear.png), [shield view](../artifacts/achilles/redesign/air/shield.png) and frame strips below cover the new attacks. The player ran all 15 variants at 1× with two cycles of each full flight. The first pass left the spear below the floor on the down air landing. After adjusting the grip and checking the new export, the lowest landing vertex sits within 0.2 native units of the surface.

| Flight and landing | Artistic verdict |
| --- | --- |
| [Nair](../artifacts/achilles/redesign/air/trace-0-0.png) · [landing](../artifacts/achilles/redesign/air/trace-0-1.png) | The shield emblem turns through camera and the spear trails behind the spin. The feet settle quickly enough to sell the short recovery. |
| [Fair](../artifacts/achilles/redesign/air/trace-1-0.png) · [landing](../artifacts/achilles/redesign/air/trace-1-1.png) | The raised spear leaves room for the rim punch. Pulling the shield in and extending the rear leg makes the second hit read as a much longer lunge. |
| [Bair](../artifacts/achilles/redesign/air/trace-2-0.png) · [landing](../artifacts/achilles/redesign/air/trace-2-1.png) | The head turns toward the target and the arms split apart. The blunt end is small from the shield side. Check that the rear flash draws the eye in a crowded fight. |
| [Up air](../artifacts/achilles/redesign/air/trace-3-0.png) · [landing](../artifacts/achilles/redesign/air/trace-3-1.png) | The point traces a clear overhead arc before the legs fold into the backflip. The fastest part is the turn back to the feet. Check early platform contact while inverted. |
| [Down air](../artifacts/achilles/redesign/air/trace-4-0.png) · [landing](../artifacts/achilles/redesign/air/trace-4-1.png) | Raising the disc above the crest leaves the point isolated below both tucked legs. A deeper knee bend absorbs the landing as the spear angles out. |

The other 59 motions match A04 byte for byte. See [movement](achilles-motion-a02.md), [specials](achilles-specials.md) and [ground attacks](achilles-ground.md) for prior reviews. Throws, reactions, ledge, entrance, selection and results were outside this review. No live emulator, multiplayer or hardware result has been observed for A05.

## Verification and source

- [Build receipt](../artifacts/achilles/redesign/air/A05/build.json) covers all 113 files in the matched package on `codex/achilles-a05`, based on `codex/achilles-a04`. ROM SHA-256 is `33f0f5689d7081d88e4387a2784256612300a7af80b61c00fdeb938cfb1bef10`.
- Reopening the scene and exporting again reproduced all 69 motions. [Vertex checks](../artifacts/achilles/redesign/air/parity.json) kept axis error under two native units for all ten new motions. [Transition checks](../artifacts/achilles/redesign/air/transitions.json) compared attack entries and exits to the reference fall and landing exits to guard. The largest gap was 0.812 units. These comparisons do not cover arbitrary interruptions.
- The [compiled attack test](../artifacts/achilles/redesign/air/A05/air.json) checked hit windows, positions, power, angles, victim records, cue requests and exits. Its 354 cases cover continued flight, landing on each tick, autocancel, the 10/11-tick Z boundary, fall speed thresholds, clearing hits and jump reset. The fixture supplies terrain, resource loading and audiovisual services.
- [Boot prerequisites](../artifacts/achilles/redesign/air/A05/boot.json), [allocation](../artifacts/achilles/redesign/air/A05/heap.json), motion payloads, [21 movement routes](../artifacts/achilles/redesign/air/A05/routes.json), [17 ground routes](../artifacts/achilles/redesign/air/A05/ground.json), [specials and rage](../artifacts/achilles/redesign/air/A05/specials.json) passed offline.
- [Source](../scripts/achilles/air) uses frozen R43 inputs and the verified A04 package. In a fresh output tree use the locked environment and one heavy-resource lease per job. From `scripts/achilles/air` the script paths are `../ground/stage.py stage --air`, Blender 5.2 in background mode with two threads running `../specials/animate.py -- air` then `-- air repeat`, `weapons.py`, `../ground/stage.py A05 --air`, `verify_air.py A05`, `../ground/verify.py A05 full --air`, `../specials/runtime_check.py A05 --air`, `review_air.py`, Node with `playback.cjs --play --film` and `film.py`. Run from the repository root with those paths prefixed by `scripts/achilles/air/`.
