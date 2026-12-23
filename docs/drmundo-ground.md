# Dr. Mundo M06 · Walk-ins welcome

December 23, 2026 · [Play M06](../artifacts/drmundo/ground/M06/ssb64asm_extra.z64) · [Compare M05 and M06](../artifacts/drmundo/ground/M06/index.html) · [Key poses](../artifacts/drmundo/ground/M06/overview.png)

Choose **Dr. Mundo 0x4D** with a **separate 32 KB SRAM save**. This is the single-fighter build. [R43](../Playtest/README.md) remains the full-roster pick. M06 retains the [movement](drmundo-movement.md), [specials](drmundo-specials.md), classic mesh, textures and rig. The next pass covers aerials and landings.

## One match

1. On Dream Land try A once, twice quickly and twice with a pause. Try standing right next to Kirby, then just outside palm range. Compare a miss with a shield and a clean hit. Check the next shield or jump.
2. Sweep at crouching Kirby, aim forward tilt low and high, and catch a jump with up tilt. Try dash A from a short dash and from a full run, including with Burning Agony active.
3. Try the five forward smash angles and a held up smash with charged smashes enabled. Listen for the hit sound over the swing. Watch where the blade ends against a shield.
4. Down smash in both directions. Put a target in front for the slam and behind for the late swat. Try A after throwing a cleaver while it is still airborne.

**Live play is open.** Project64 and N64 still need checks for close-range spacing, hitstop, shield response, slopes, interruption into the next input, mix and effect placement. The new poses move the centers of the existing hitboxes. Base damage, launch data, local collision volumes, active frames, charge clocks and movement commands are unchanged. Actual reach can change.

## Attack review

Reviewed all 17 grounded attack clips out of 67 custom clips. The remaining 50 and inherited bank are unreviewed in this pass. The two-jab chain has no third or rapid jab. The four middle forward angles now have their own clips. Damage below is fresh and uncharged. Frame ranges include the last active tick.

| Attack | Hit window and damage | Artistic verdict at match scale |
| --- | --- | --- |
| [Jab and follow-up](../artifacts/drmundo/ground/M06/rounds.png) | 6–8 for 5%, then 10–13 for 9% | Acceptable offline. The old punch hid behind the blade. Mundo pulls it away, opens the left palm and answers with a short cross-body swing. The first draft overshot close range. The palm now starts closer and sweeps out. Reviewed solo, buffered and late chains. |
| [Dash attack](../artifacts/drmundo/ground/M06/rounds.png) | 9–16 for 12% blade or 8% shoulder | Acceptable offline. He drops from his run into a braced check, takes a scrambling step and digs in. The running entry pose matches run frame zero. Other stride phases need play. |
| [Five forward tilts](../artifacts/drmundo/ground/M06/tilts.png) | 10–14 for 11% | Acceptable offline. Elbow leads the flat of the blade. The wrist rolls over and a small recoil brings it back. All five heights stay ordered. |
| [Up and down tilts](../artifacts/drmundo/ground/M06/tilts.png) | Up 11–16 for 12%, down 9–12 for 9% | Acceptable offline. The rising hook sweeps past his ear as he cranes his neck. The ankle hook now passes much nearer the floor and ends on the crouch pose. |
| [Five forward smashes](../artifacts/drmundo/ground/M06/smash.png) | 17–21 for 18%, hold at 11 | Acceptable offline. He points out his patient and winds up behind his head. The boots plant as he chops, his head dips after impact, then he yanks the blade back. M05 barely changed between charge and contact. |
| [Up smash](../artifacts/drmundo/ground/M06/smash.png) | 13–18 for 16%, hold at 8 | Acceptable offline. A squat opens into a full-body heave. The blade rises through the active window. He searches overhead as he recovers. |
| [Down smash](../artifacts/drmundo/ground/M06/smash.png) | 15–19 and 32–36 for 14% each, hold at 10 | Acceptable offline. Steel lands in front, a look over his shoulder leads the backhand. The corrected wrist clears the floor by eight model units at tick 18. The clang, dust and small shake belong to the floor strike, including on a miss. |

## What the checks cover

- The [local viewer](../artifacts/drmundo/ground/M06/index.html) uses decoded tracks and the original fitted surfaces at equal scale. Press **Contact** for projected strike circles or **Sound on** for the custom cues. The green bar marks active frames. Hold length is illustrative. The camera follows Mundo. Native dash travel, impact audio, hitstop and effects are external. The [playback check](../artifacts/drmundo/ground/M06/playback.json) rendered all 3,248 timeline steps across ten sequences in both directions. Refresh can skip displayed frames. Pause and step to inspect each pose. Also reviewed the [front](../artifacts/drmundo/ground/M06/front.png) and [opposite side](../artifacts/drmundo/ground/M06/reverse.png).
- [Reopening the scene](../artifacts/drmundo/ground/M06/reexport.log) reproduced the new clips and all M04 and M05 actions. [Measured joins](../artifacts/drmundo/ground/M06/geometry.json) match idle, crouch, run zero or the earliest jab handoff as appropriate. Four new tracks bring the scene to 68 actions. Three new mono cues cover the palm, the heavy swing and the steel strike. Lighter blade swings reuse the M04 swish.
- [Compiled commands](../artifacts/drmundo/ground/M06/ground.json) and [native checks](../artifacts/drmundo/ground/M06/native.json) cover 20 forward angle selections, both jab branches, 14 short or full charge cases, 36 interruptions, sound and effect requests and 246 dash physics samples. [Unbuffered exits](../artifacts/drmundo/ground/M06/finish.json) request crouch after down tilt and idle after the other attacks in both directions.
- [Contact checks](../artifacts/drmundo/ground/M06/contacts.json) supply decoded joint matrices to the game's native point transform. All 198 active samples cover the intended surface, with at least 3.45 model units of clearance. Both dash contacts share one victim record. All 34 entries redraw a blade from an empty grip. These checks supply controller state, resource services and graphics caches. They do not run an opponent simulation.
- [All 67 files and prior checks](../artifacts/drmundo/ground/M06/checks.json), [24 movement routes](../artifacts/drmundo/ground/M06/movement.json), [boot audit](../artifacts/drmundo/ground/M06/boot.json) and [motion allocation](../artifacts/drmundo/ground/M06/heap.json) passed. The [build receipt](../artifacts/drmundo/ground/M06/build.json) records the 286 installed files. Run `./scripts/build-drmundo.ps1` in the locked environment for a new scoped build. The [ground scripts](../scripts/drmundo/ground) retain the M05 comparison and M06 development workflow.

M06 SHA-256 is `2070a877621839419d7bfb928381fed736e56c0a4e0482f04f426414ee789a4d`.
