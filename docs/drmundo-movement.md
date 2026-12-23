# Dr. Mundo M05 · House calls

December 23, 2026 · [Play M05](../artifacts/drmundo/movement/M05/ssb64asm_extra.z64) · [Watch M04 and M05 together](../artifacts/drmundo/movement/M05/index.html) · [Key poses](../artifacts/drmundo/movement/M05/overview.png)

Pick **Dr. Mundo 0x4D** with a separate **32 KB SRAM** save. M05 includes the [M04 specials](drmundo-specials.md). The original classic mesh, textures, rig and combat tuning are intact. [R43](../Playtest/README.md) remains the daily full roster.

## One match on Dream Land

1. Let him take two breaths and inspect the cleaver. Walk slowly past Kirby, increase the stick pressure, then dash. Check that the feet read at normal match distance and the blade clears his grin.
2. Reverse a run twice, stop and jab. Turn from standing, crouch, wait for the peek and jump out. Try a dash with Burning Agony active. Try moving with the cleaver still in flight.
3. Compare a forward hop, backward jump and backward double jump. Land early on a platform and again after a fast fall. Check when shield or A becomes available.
4. Up B below the ledge, miss once on purpose, then land the next attempt. Check the difference between an ordinary fall, a spent double jump and the helpless scramble.

Project64 and N64 play are open. Watch in particular for boot drift on slopes or at intermediate stick pressure, a snap on an interrupted pivot, platform contact during the backflip, and any difference in control after landing.

## Movement review

**Acceptable offline for all 23 movement clips** across 24 action routes. Reviewed 23 of 63 custom actions in this pass. The other 40 and the inherited bank are **unreviewed here**. The jab and Up B launch appear for transition context. R43 still has the original movement.

| M05 group | Changes and artistic verdict |
| --- | --- |
| [Idle and three walks](../artifacts/drmundo/movement/M05/ground.png) | Acceptable offline. The old idle scarcely moved in profile. Two breaths, a head tilt toward the blade and a late wrist drop give him a quiet joke. The walks share foot phase, with a larger arm swing as speed builds. |
| [Dash, run and brake](../artifacts/drmundo/movement/M05/ground.png) | Acceptable offline. The blade used to cover his face. Lowering the carry shows his grin and the free fist. Peak fore-aft boot separation grew from 68 to 266 model units. The first revision scraped the floor. The revised wrist and heel arc clear it through both strides. |
| [Both turns and three crouch actions](../artifacts/drmundo/movement/M05/pivot.png) | Acceptable offline. Standing turns lead with his head. Running turns give his shoulders time to overtake the planted hips. Crouch drops his chest, holds the blade low and lets him peek before rising. |
| [Shared jump preparation and four jumps](../artifacts/drmundo/movement/M05/air.png) | Acceptable offline. A compressed takeoff opens into a forward reach or a backward lean. The double jump has a higher reach going forward and a tucked backward somersault. Kept the native pivot program. |
| [Three falls](../artifacts/drmundo/movement/M05/air.png) | Acceptable offline. M04's ordinary descents looked upright and almost motionless. Each new 32-tick cycle reads differently. He braces after the first jump, reaches up after the second, and windmills his arms after Code Purple. |
| [Three landings](../artifacts/drmundo/movement/M05/plant.png) | Acceptable offline. A shallow catch, a longer compression at half rate, and a two-boot slam with a late chin dip separate the landings. They all finish on the idle entry pose. |

## Evidence and reproduction

The [viewer](../artifacts/drmundo/movement/M05/index.html) uses the fitted triangles and decoded tracks at equal scale. It follows the body. Floor travel, air height and example landing times are illustrative. The [playback check](../artifacts/drmundo/movement/M05/playback.json) rendered ten sequences in both directions and exercised the 60-tick timeline, stepping and narrow layout. Display refresh can skip frames. Pause and step for individual poses.

- The [reopened scene](../artifacts/drmundo/movement/M05/reexport.log) reproduced all 23 movement clips and the six special starts. The edited source retains the 61 original action names plus three crouch actions. All loops close. The [23 measured joins](../artifacts/drmundo/movement/M05/measurements.json) include both jump directions, the reversed stance, crouch, fall entries and landing exits. Maximum vertex gap was 1.03 model units at the end of the backward double jump.
- [Compiled routes](../artifacts/drmundo/movement/M05/movement.json) and [checks](../artifacts/drmundo/movement/M05/checks.json) cover all 63 packed custom files, the shared shield and normal jump preparation, original command pointers, hidden root programs and all six special inputs. The [boot audit](../artifacts/drmundo/movement/M05/boot.json) and [98-fighter allocation scan](../artifacts/drmundo/movement/M05/heap.json) passed with a 51,488-byte motion heap.
- [Ground checks](../artifacts/drmundo/movement/M05/native-ground.json) ran the ROM movement code offline through 72 walk transitions and 28 dash thresholds. On the two tested foot plants, maximum slip at normal size was 0.52 model units across both directions.
- [Turn, jump and landing checks](../artifacts/drmundo/movement/M05/native-air.json) covered 22 animation loads and 197 pose checks. Both running turns changed facing on tick 19 and resumed running on tick 28. All four jumps led into the intended fall and played through its first loop. Both regular landings returned to idle. The largest measured gap across those turns and jump exits was 1.03 model units. The [CPU test](../scripts/drmundo/movement/native.py) runs offline with allocation, terrain and rendering handled outside the test.

Run `./scripts/build-drmundo.ps1` in the locked project environment to verify the installed scene and produce a new scoped build. The [development scripts](../scripts/drmundo/movement) use the preserved M04 input workspace and a separate staging tree. The [build receipt](../artifacts/drmundo/movement/M05/build.json) lists all 279 installed inputs.

M05 SHA-256 is `51a7505ca2df877fb2042fd0863000b85d032367fad01b6552441633eccb1801`.
