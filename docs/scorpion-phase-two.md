# Scorpion Phase 2 · December 19

[Play the test ROM](../artifacts/n45/SCORPION-PHASE2-20261219-SRAM32.z64) · [Compare both builds](../artifacts/n45/view/index.html) · [Watch the 11-second comparison](../artifacts/n45/view/highlights.gif) · [Open the editable scene](../artifacts/n45/workspace/extra_characters/Scorpion/scorpion.blend)

Pick **Scorpion 0x4D**. This test adds only Scorpion to the Remix base roster. Use **32 KB SRAM** and keep its save separate from R42. R42 remains the full-roster pick.

## Try this on flat ground

1. Dash, hold for two strides, release and turn around. Repeat with a hard reversal in mid-stride. Watch the planted boot, the shoulders and the first step in the other direction.
2. Jump forward and backward. Try a second jump early and late. Watch the knee lift, when the feet open for landing and how quickly the hands settle.
3. Tap A twice. Try high, middle and low forward tilts, then up tilt and down tilt. Look for the guard hand near the mask and see if the strikes reach where the fists and boots appear.
4. Run into A, try all three smashes, then land during each of the five aerials. Try a late landing too. Check for a snap when an input interrupts an earlier pose.
5. In a mirror match, repeat facing both ways. Check the hood, hips, frame pacing, KO, respawn and next round.

## What changed

The 35 new clips use the Phase 1 mesh, original MK4 textures and fixed limb lengths. The engine still controls acceleration, launch, airtime, damage, hit timing, charge and recovery. A new pose can change reach. The attack spheres now fit the rebuilt fists, right forearm and both boots. Hand radii are 38, boot radii are 62 and the right forearm radius is 67 at standard size.

| Group | Changes in the scoped build |
| --- | --- |
| Dash, run, braking and two turns | The hips lead the push, the opposite arm swings, the sole plants for three samples and the guard closes on release. Both turns carry the body rotation through the animation until the next state takes over. |
| Jump squat, two ground jumps, two second jumps and two falls | Match the fourth squat update to launch. The forward tuck and backward opening lead into a common falling stance. Preserve the engine’s backflip. |
| Two normal and five aerial landings | Legs absorb the impact first. The hands follow a beat later. Down air and heavy landing go deepest. |
| Two jabs, five tilt variants, three smashes and dash attack | Lead straight into rear cross, chambered front kicks at three heights, a rising punch, a low sweep, a two-sided sweep and a driving forearm. |
| Five aerials | Split kick, front kick, rear heel, rising fist and downward strike, followed by a return to the falling stance. |

## What to look for in the preview

[Transitions](../artifacts/n45/view/transitions.png) · [Run and turn](../artifacts/n45/view/stride.png) · [Jump sequences](../artifacts/n45/view/jumps-packed.png) · [Hands](../artifacts/n45/view/hands.png) · [Kicks](../artifacts/n45/view/boots.png) · [Aerials](../artifacts/n45/view/flight.png)

The side view makes the change of weight clearest on jab two, the low sweep and the return from a hard turn. The kicks now fold and recover under the hips. The fall stays restrained in preparation for contact. The main open question is how mid-stride attacks, second jumps and interrupted aerials feel when the player chooses the exact frame.

The comparison shows the installed animation packets at the same scale. The line across each preview marks the model origin. The air flip can cross it because the preview omits jump height. The viewer has 17 timelines, camera rotation, frame stepping and an arm visibility switch. The GIF samples every other animation tick. The previews leave out stage travel, controller timing, hitstop and opponents. The heavy landing uses half speed in the tested engine path. The viewer plays the underlying source ticks.

## Evidence and limits

[Build receipt](../artifacts/n45/Scorpion/build.json) · [Compiled files](../artifacts/n45/Scorpion/phase-proof.json) · [Pose checks](../artifacts/n45/measure.json) · [Turn and air checks](../artifacts/n45/Scorpion/turn-air.json)

The ROM contains the expected 62 animations, model, both detail levels, selection bindings and 49 checked in-match action routes. Reopening the Blender scene reproduced all 35 changed animation packets, the main resource and the model byte for byte. The 68 endpoint comparisons use the exported vertices and account for the new direction after a turn. The largest measured difference was 0.27 model units. The native standing and running turn handoffs in both directions were under 0.29 game units.

The [native loader and movement checks](../artifacts/n45/Scorpion/native-loader.json) covered 38 ordinary clips at load, 1,524 clock observations, walking speed changes and 14 dash transition cases. With native movement advancing 75 units per tick, the largest measured boot displacement over a three-sample run plant was 0.524 game units. The [air checks](../artifacts/n45/Scorpion/turn-air.json) also exercised the hidden motion parts, both squat inputs, fall selection on all four jumps and normal landing speeds.

The [combat checks](../artifacts/n45/Scorpion/basic-attacks.json) exercised 11 groups of assertions on the compiled commands, including the buffered jab, charge, hit timing, double sweep reset and aerial landing rules. The visible attacking limbs fit within their active spheres at half, standard and double size facing either direction. [Allocation checks](../artifacts/n45/Scorpion/heap.json) covered all 98 slots and found the same 12,304-byte animation bank size as Phase 1.

The remaining 19 clips still use the previous conversions. These cover specials and their fall and landing, grabs, throws, taunt, entry, selection confirmation and results. The eight Phase 1 actions are unchanged. Sub-Zero and the shared full roster are untouched. Live Project64 play, hardware, arbitrary cancels, two-player timing and performance remain open.

## Source checkpoint

The isolated build lives in `artifacts/n45/workspace` and the matched checkpoint is on `codex/scorpion-phase2`, based on `codex/scorpion-phase1`. The shared checkout retains the previous installed package. The new [authoring script](../scripts/ninja_rebuild/phase_two.py) reads the Phase 1 scene, replaces just the 35 named actions and reopens the saved scene to export. [Package checks](../scripts/ninja_rebuild/phase_two_package.py) regenerate attack geometry and verify the unchanged events. The [offline checks](../scripts/ninja_rebuild/phase_two_checks) read the isolated assembly and its receipts.

ROM SHA-256 `d22027c70ba414c67649f44e985ca5c2cb1280602ac956725d6f0a68fb065c5e`
