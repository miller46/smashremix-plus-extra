# Dr. Mundo M04 · Doctor’s orders

December 23, 2026 · [Play M04](../artifacts/drmundo/specials/M04/ssb64asm_extra.z64) · [Compare R43 and M04 frame by frame](../artifacts/drmundo/specials/M04/index.html) · [Pose sheet](../artifacts/drmundo/specials/M04/overview.png)

Pick **Dr. Mundo 0x4D** in this single-fighter build. Give it a separate **32 KB SRAM** save. [R43](../Playtest/README.md) remains the daily full roster with the original Mundo at 0x56. The classic model, tongue, torn lapels and chunky boots are unchanged. The three new moves give the big man his own version of first aid.

## Two controllers on Dream Land

1. **Neutral B · Infected Cleaver.** Stand close to Kirby, then move halfway across the stage. Throw from the ground and on the way down. At full speed, follow the blade from the fingers into a tumble. Try another throw while the first is still out, a forward tilt, shield contact and a reflection against Fox. Check that only the throwing hand loses the blade and that the next swing has a blade.
2. **Down B · Burning Agony.** Start at 0%. Slap the belly, run through Kirby and jump. Leave it on for three seconds, then try turning it off early on a second use. Expect 6% total self-damage for a full burn. Have Kirby shield, escape and punish the startup. Check for accidental repeated hits, missing fire, slowdown or flames left behind after a KO. Repeat with two Mundos and switch off just one ring.
3. **Up B · Code Purple.** Drop below each ledge and try it out of a fast fall. Hold inward while his fist hits his chest. Try again with a neutral stick after the input. Test the rising fist against a fighter above him and the shoulder against a fighter alongside. After a miss, watch for a catchable ledge or a vulnerable fall into a heavy landing. Check recovery after a grab, respawn and rematch.

**Project64 and N64 remain untested.** In particular, check the release sound in the mix, the hand at gameplay distance, shield push, simultaneous effects and ledge reach. No full-roster promotion yet.

## Tuning in this build

| Move | Startup and motion | Contact and limits |
| --- | --- | --- |
| [Infected Cleaver](../artifacts/drmundo/specials/M04/cleaver.png) | Wind up through frame 13, throw on 14, finish at 46. The blade turns every 12 ticks and lives for up to 70. | 10%, 65 units per tick. On a successful spawn the hand drops just the blade and plays one swish. It stays empty through frame 23 on a close hit and while an owned shot is out. A fresh throw or normal attack draws a new blade. A failed spawn keeps the blade. |
| [Burning Agony](../artifacts/drmundo/specials/M04/burn.png) | Toggle on frame 7. The gesture ends on 22. Three flames orbit his waist on a 36-tick cycle as he moves and attacks. | One shieldable fire field deals 3% with a low outward launch and a 30-tick wait per opponent. Pay 1% on ignition and every 30 ticks through tick 150. Expires at 180. Shield, grab, damage, ledge, Up B and KO put it out. No healing or refund. |
| [Code Purple](../artifacts/drmundo/specials/M04/rise.png) | Arrest the fall, thump the chest, launch on 7. Left fist leads. The green heartbeat trails behind for 12 ticks. | One hit on 8–17. Fist 11%, shoulder 9%, body 7%. The pulse cannot hit. Steer horizontally. No armor or healing. Enter helpless fall on 40, then [fall and landing](../artifacts/drmundo/specials/M04/fall.png) use a 24-tick loop and 22-tick settle. |

The fire uses the game’s fire element and a short push. Stronger knockback remains an option if an opponent cannot escape. The health cost, hit delay and recovery distance are starting values for a match.

## Motion verdict

**Acceptable offline for the eight changed actions out of 60 custom actions.** Reviewed both facings at equal scale against R43, including ground and air windups, release and follow-through, ignition and return, the launch into the fall loop, its wrap and landing compression. The [viewer](../artifacts/drmundo/specials/M04/index.html) uses the decoded joint tracks and packed geometry. It illustrates the effects and flight relative to Mundo. The viewer holds the last pose at clip end and does not simulate the match camera, terrain or automatic transitions.

- The planted turn into the wrist snap makes the suddenly empty hand readable. The air version pulls the knees in. At close range the ten frames of empty follow-through keep the weapon from popping straight back into his fingers.
- Pulling the blade behind the hip at the height of the flare keeps the grin visible. The slanted fire passes in front of and behind his belly. Shield contrast still needs a live check.
- The chest dips before the free fist leads the leap. His arms and boots scramble on the way down. The boot fix removed the old knee flips, with less than half a model unit of drift across the planted sections. Both rises match the first falling pose, and the falling loop closes. Live ledge, hitstun and landing interrupts remain open.

The other 52 custom actions, inherited clips, unrelated transitions and presentation were **unreviewed in M04**. The earlier [R43 assessment](drmundo-plan.md) flagged the run and similar-looking A attacks. Start with the run and reversal next.

## Reproduction and evidence

The [installed package](../extra_characters/DrMundo/README.md) matches the 276 inputs of the [scoped build](../artifacts/drmundo/specials/M04/build.json). From the repository root, run `./scripts/build-drmundo.ps1` with the project environment and Blender 5.2 installed. The wrapper takes the shared lease, checks package hashes, verifies a fresh export from the saved scene, assembles Dr. Mundo, and runs the compiled checks. Use `-SkipExport` to skip the Blender comparison. Rebuilds are under `artifacts/drmundo/specials/rebuild-*`. The development steps for M01–M04 used an isolated R43 workspace. Their historical reports predate the final tuning.

- [Reopened scene](../artifacts/drmundo/specials/M04/reexport.log) and [motion measurements](../artifacts/drmundo/specials/M04/motion-checks.json) cover the eight exports and the original face mask. Removing the 104 weapon faces preserves all 213 hand triangles. [Browser check](../artifacts/drmundo/specials/M04/playback.json) covers 16 playback cycles and the controls.
- [Compiled checks](../artifacts/drmundo/specials/M04/checks.json) exercise six stick and B routes plus no-tap controls, [the native cleaver constructor](../artifacts/drmundo/specials/M04/cleaver.json), 280 rotation steps, close hits, failed spawns, overlapping throws, reflection, two independent rings, hurt and shield timers, 20 launches, the native hitbox parser and exit paths. The fixtures substitute engine services including world contacts, audio playback and damage display. The [air velocity trace](../artifacts/drmundo/specials/M04/travel.json) peaks 876.6 units above the start in the neutral case. This is a velocity calculation without stage geometry.
- [Boot prerequisites](../artifacts/drmundo/specials/M04/boot.json) and [allocation](../artifacts/drmundo/specials/M04/heap.json) passed offline. All 60 custom animation payloads and the main, fighter and weapon files matched the built data. The 98-fighter allocation scan returned a 51,488-byte motion heap.

M04 SHA-256 is `c64e1e987353e0de05a852d865f38edadf657c97834cf82d25f263485510d672`.
