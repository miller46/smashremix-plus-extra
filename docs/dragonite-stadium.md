# Giant Dragonite · D4

[Play D4](../artifacts/dragonite/stadium/D4/DRAGONITE-D4-SRAM32.z64) · [Short motion reel](../artifacts/dragonite/stadium/D4/motion.gif) · [Full kit and D1 comparison](../artifacts/dragonite/stadium/D4/index.html) · [Source and fitted views](../artifacts/dragonite/stadium/fit.png)

Use **Dragonite 0x4D** in this single-addition build with its own fresh **SRAM32** save. Keep the daily R44 roster and save separate. One fighter owner on `codex/character-consolidation`. The [build receipt](../artifacts/dragonite/stadium/D4/build.json) records the package, file hashes and fighter ID.

D4 SHA-256 `34525ebeae602499d5daaba407345d9bcccb5c194b848d87df7e03e212929a39`

## First match

On Dream Land, have P2 pick a short fighter. Try the wave on selection, an idle sniff, a turn, a running stop and a taunt. Watch the space between Dragonite’s feet and belly. Pick a different color for a two-Dragonite rematch. Hit one player out of Hyper Beam while the other fires. Look for lingering fire, swapped coats and the wrong announcer call on results.

| Input | What to try |
| --- | --- |
| Jump, then five fresh air jumps | Tap for a wingbeat and steer each one. The sixth air tap should give no lift. A held input should give no extra flaps. |
| Neutral B · Dragon Rage | Start centered. Tilt up or down during the breath. The 16% blue projectile leaves the moving mouth on frame 14. Try the 8% close flame against someone pressed against his belly. |
| Down B · Hyper Beam | A long windup, then a gold beam on frames 27–39. It hits for 29% and leaves an opening until the 66-frame move ends. Test the last ring and interrupt the charge. |
| Up B · Body Slam | Steer toward a platform before the frame 7 launch. The dive starts on frame 20. A clean belly spike can deal 23%. Landing sends out a short 15% shock on both sides. This spends the remaining jumps. Try it over land first. |
| A and grabs | Jab twice, scoop with Up Tilt, punish a jump with the horn on Up Smash and catch someone behind with the second Down Smash hit. Try Down Air into landing, then a grab, hold, throw in each direction and immediately grab again. |

The small wings work hard to move a body this large. A wave and bounce on selection, a curious nose in idle, a chest-out taunt and a pleased belly pat or airborne twirl on a win keep him friendly. He applauds with his head down on a loss. Four coats keep the gold limbs and recolor the torso, head, tail and stock marker. The announcer says “Dragonite” using a splice from the project's Dragon King and Meta Knight calls. The roar and beam are two original Sound effects. Some effort, impact and KO cues use existing effects.

## What changed

- D1 established the actual Stadium mesh, its textures, a working carrier, the three specials, A moves, air moves, grabs and presentation.
- D2 joined the ankles to the feet under load, separated the victory acting from selection, reduced repeated flight lift and added the blue breath at point blank. It also let the landing absorb the last part of Body Slam.
- D3 closed the remaining hip holes, planted the feet during takeoff, distinguished the upward attacks, turned the whole body through the victory spin and brought the second sweep behind him. [D2 and final poses at matching scale](../artifacts/dragonite/stadium/D4-comparison.png)
- D4 sets camera center, close-up distance and base zoom to the Giga Bowser values in this build. The model is already large in its own joint coordinates. Map collision height is 905 versus 850 for Giga Bowser. Dragonite is narrower and has a shorter horizontal ledge reach. The native camera fields are at 0x8C and 0x90. The config writer swaps their names, so the source sets them directly. [Compiled dimensions](../artifacts/dragonite/stadium/D4/size.json)

## Motion review

The viewer decodes the exported motion files and packed mesh. **Full kit** cuts between actions in place at nominal timing. **Compare with D1** shows matching poses at the same scale. Turn it off and use the side view to aim the projected shot. The GIF is an offline 20 fps selection. The review below covers sampled poses in all 67 owned streams, the named joins and 11 native sequences. It does not certify continuous gameplay or every frame of acting.

| Group | Offline verdict and remaining evidence |
| --- | --- |
| [21 movement clips](../artifacts/dragonite/stadium/D4/Movement.png) | Acceptable offline at sampled frames. The nose leads the turn. The short wing stroke and curled feet sell the lift. Check repeated taps, foot sliding at stage speed and recovery under platforms. |
| [8 special and recovery clips](../artifacts/dragonite/stadium/D4/Specials.png) | Acceptable offline. The two breath attacks share a crouch and have different buildup, duration and recoil. The dive shows the belly before the wings settle. Check drift, landing shock, blue fire height and real light effects. |
| [17 ground attacks](../artifacts/dragonite/stadium/D4/Ground.png) and [5 aerials plus their landings](../artifacts/dragonite/stadium/D4/Air.png) | Acceptable offline at sampled frames. Up Tilt now presents a paw, Up Smash a horn, and Up Air folds the tail high. The rear sweep follows the visible tail. Check close jabs, angled reaches, both sweeps and Z-cancels against moving players. |
| [4 grab and throw clips](../artifacts/dragonite/stadium/D4/Grabs.png) | Acceptable offline for the solo arm reach and release. **Unreviewed** for visual contact with a victim, hold acting, escape and timeout. The compiled exercise verifies ownership, timing and damage. |
| [7 acting and menu clips](../artifacts/dragonite/stadium/D4/Acting.png) | Acceptable offline. The wave, pats, spin and applause are distinct. Check the entrance camera, tiny HUD, nameplate, call level and color readability with two players. |
| [Inherited reactions](../artifacts/dragonite/stadium/D4/Reactions.png) | Sampled shield start, forward roll, high and low hurt, tumble, tech, get-up, ledge wait, item throw, heavy pickup and revive. The curled silhouette stays readable. Roll and tech pass below the in-place guide without stage travel. Floor clearance, shield blending, ledge grip, KO and the other inherited actions are **unreviewed** in context. |
| [18 joins](../artifacts/dragonite/stadium/D4/Transitions.png) | Direct cuts across approach, reversal, jump, recovery, strikes, throws and return to neutral. Body Slam carries its weight through the landing. Jump squat into takeoff and the jab chain cut more sharply in place. Native blending, interruptions, actual movement and cancel timing need live review. |

## Verification and rebuild

[Boot integrity](../artifacts/dragonite/stadium/D4/boot.json) · [Motion and menu allocation](../artifacts/dragonite/stadium/D4/allocation.json) · [Flight inputs](../artifacts/dragonite/stadium/D4/flight.json) · [Aim](../artifacts/dragonite/stadium/D4/cast.json) · [Special exits](../artifacts/dragonite/stadium/D4/exits.json) · [Display ownership](../artifacts/dragonite/stadium/D4/props.json) · [Target estimates](../artifacts/dragonite/stadium/D4/contact.json) · [Throw releases](../artifacts/dragonite/stadium/D4/release.json) · [Presentation](../artifacts/dragonite/stadium/D4/presentation.json)

The [source comparison](../artifacts/dragonite/stadium/D4/transitions.json) checked 2,961 motion samples. The largest joint position difference from the source pose was 1.38 runtime units or less. The compiled checks covered 24 flight inputs, six special routes and 28 aim combinations, including shots facing either way. A separate failed projectile allocation exited cleanly. The display check switched two actors independently, including interruptions. The attack study covered 261 active ticks across 28 routes. The rear sweep covered the tail tip on all six active ticks. Both facings released once for 14% forward on frame 20 or 16% backward on frame 22, then reached the next grab search on frame 10.

The tests execute selected compiled instructions with stand-ins for engine services. The target estimates project the active collision commands onto short and tall targets in model space. They omit travel, shields and hit reactions. Project64 and N64 play remain open. Prioritize camera framing, ledge reach after wingbeats, two-player effects, throw alignment and a rematch.

The matched [character package](../extra_characters/Dragonite) includes the fitted Blender scene, rig, profile, 67 animation bindings, a hold action exported as a table, the retargeted guard and 159 inherited animation resources. The [source record](../extra_characters/Dragonite/stadium.json) identifies the supplied USA Rev 2 Stadium model, species 149. All 679 source triangles and the 12 original maps feed the fitted character. The added rigid joint covers close gaps. The earlier Wii U study is separate.

From this checkout use `./scripts/build-dragonite.ps1 -Version D5 -Preview` with an unused version. Add `-Refresh` when shared inputs change. The wrapper uses the locked environment, a private build tree and a single heavy lease per job. Keep the local model records in `artifacts/dragonite/stadium` for contact and render checks.

For a new fit, [authoring scripts](../scripts/dragonite/stadium) run in order under the same lease. Run `import_stadium.py` with the supplied GLB, then `body.py` and `compat.py` with the existing classic native inventory. Run Blender 5.2 in background mode with two threads and `scene.py`. It saves and reopens the scene before encoding. Run `package.py` for the matching body, hit commands, mouth origins, stock icons and costumes. Keep the checked-in audio unless recutting from the supplied calls and the local Sound takes. Run the wrapper again, then `reactions.py`, `transitions.py` and `compare.py D2 D5` under the lease with the matching version. Preserve the old inputs, reports and playtest builds.
