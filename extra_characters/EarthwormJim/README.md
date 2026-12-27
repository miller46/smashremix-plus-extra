# Earthworm Jim

Jim is a curious, springy worm trying to look tough in an oversized suit. The worm lags a reversal, lashes through a smash and peers out independently at select. The broad blue gloves swing on the run, brace the gun under recoil and flash the muzzle for the crowd.

## J04 · December 26

[Play the single-extra ROM](../../artifacts/jim/J04/candidate/JIM-J04-SRAM32.z64) · [Motion viewer](../../artifacts/jim/J04/index.html) · [ROM verification](../../artifacts/jim/J04/candidate/verification.json) · [Contact samples](../../artifacts/jim/J04/candidate/contacts.json)

ID `0x4D` · legacy SRAM32 · 62.5 MiB · SHA-256 `42b0ded5c501240f7cd9029a429a7bb04f6de0b4384ba7a47b7edac23adb7337`. Use a cold boot with 8 MB RDRAM, a fresh separate SRAM32 save and no older states. Keep R53 as the daily roster. No live Project64 or N64 results yet.

Jim's main file now has a native relocation to file 6. Each shot uses the calling actor's loaded resource. An absent resource skips the shot. All 109 manifest files match the private package. Offline checks cover the boot path, 62 files on 76 animation routes, the six B inputs, 24 callback cases, eight costume changes, the grab wait exit, both throw directions on both facings, and 11,920 bytes of motion allocation. The fast callback tests replace engine services. Use the Dream Land trace for actual combat evidence.

[Dream Land trace](../../artifacts/jim/J04/candidate/battle.json) · Two Jims, Mario and Kirby, 88 scheduled ticks after setup. Two costume tables were checked in that scene. The test enters the initial B, Down B and Up B through compiled move routines. The second Jim then receives a simulated B press on tick 52 and release on 76. Weapon creation, collisions, damage, hitlag, physics and status changes run from the ROM. Graphics and audio output are absent.

| Actor | Observed result |
| --- | --- |
| Jim on port 1 | Ray created at tick 6. Mario took 2% at 8. Jim returned to idle at 18, started Up B at 22, rose 1,181 units, entered special fall at 63, landed on the platform at 77 and returned to idle at 88. |
| Jim on port 3 | Whip hit Kirby for 11% at tick 16. Jim returned to idle at 47. Holding B produced shots at 58, 65 and 72. Kirby reached 13%, 15% and 17%. Jim returned to idle at 84. Kirby was still in hitstun when the trace stopped. |

**Next on controllers** · Pick two colors and test the standing burst against shield. Interrupt the whip, then try a short-hop shot and steer the rotor in from each ledge. Lose a stock, return to character select and rematch. Confirm that the colors stay separate, each gun returns to its holster and the worm returns to the collar. The trace does not cover shield, interruption, edge grabs, aerial inputs, respawn, reselect or rematch.

Both jabs, neutral forward tilt, grab, ground whip and air whip overlap all five captured targets in the close-spacing probe. The high forward tilt passes above shorter fighters. At minimum separation, one direction of the low smash still shows a small gap on Donkey Kong. That test measures sampled positions, without collision response or controller timing.

## What to try

Jack specified rapid B, a detachable head whip on Down B and a helicopter head on Up B. Timings, numbers, steering, alternate colors and the choice of the Base Human normals are provisional.

* **B** draws the supplied gun. Tap for one 2% ray. Hold to repeat every seven ticks from the ready stance. A ray has 16 ticks of travel at 144 units per tick. Try a jump or a shield, then punish the holster. The model on the belt is the same gun.
* **Down B** reaches into the collar with the right glove. The suit plants, whips the worm forward on ticks 16–20 and puts him back. The tip is worth 14%, the shaft 11%. Step just beyond the tip, then attack the return before tick 40.
* **Up B** winds up, turns the worm four times and lets the boots trail. Steer left and right during 28 ticks of lift. The spin can hit overhead on ticks 9–33. Below a ledge, plan for a committed fall after tick 42. Test the early landing too.

**Skip J02 and J03 for play.** The first shot in the J03 Dream Land test found a null ray resource in the weapon constructor. J02 shares that loading path.

## Source and checkpoints

The two supplied N64 Earthworm Jim 3D archives are identified in [provenance.json](provenance.json). Both supplied OBJ meshes, their texture maps and the ray's six triangles are used. The older scenes supplied no usable skeleton or motion. This folder owns [jim.blend](jim.blend), profile, bindings, assembly, encoded audio, model and matching motion exports. Keep the packed scene and the complete set together. [Jim's tools](../../scripts/jim) use the local 26-joint library, donor resource contract and the common grab fixture. The worm stretches on the neck with reciprocal scale at the eyes. Joint 14 carries the ray gun. No separate worm actor has to survive an interruption.

* **J01** · [Source, fitted rest, select, idle, step and crouch](../../artifacts/jim/J01/fit.png) · 54 common clips · scoped 0x4D SRAM32 · `ac0429bc9bfedd0ada631d38223302d37ac59e2147f929aadcd5f2b4dd3ad0fe`. The profile hid the pupils and the glove was much too high against Kirby. Keep the silhouette, turn the eyes and fit the shoulder sockets before working on the specials.
* **J02** · [First specials and J01 comparison](../../artifacts/jim/J02/index.html) · [ROM checks](../../artifacts/jim/J02/candidate/verification.json) · scoped 0x4D SRAM32 · `ce7e3bd70d912d42f022cf271acd4870f22c1ab2a71f5eae59a15e65e9207440`. Both eyes now read in profile. The collar visibly empties and the glove leads the whip. The firing line is high and the rotor separates slightly from the collar. Lower the gun and whip, seat the spinning neck and test two suits together.
* **J03** · [62 clips and four suits](../../artifacts/jim/J03/index.html) · scoped 0x4D SRAM32 · `9b2411267dddde1dccec7de664fa10f6210b64919db74e9b2c6fb2a63f8f481a`. A planted stance lowers the local muzzle from 398 to 303 at tick 6. The glove now brings the whip down into Kirby's reach. The spinning neck stays seated. Static routes, the paired hold test, and callback tests passed before Dream Land exposed the load issue at 0x801658E8. Repair the load dependency and verify actual spawns before delivery.

Sound generated the spoken name, ray and whip crack. Local takes were trimmed, resampled and encoded as mono 16 kHz VADPCM. [Sound receipt](sound.json) records their source hashes. The decoded call has three distinct beats. The short zap and snap still need an in-game mix check. Ordinary reactions use shared sounds. No Jim dialogue or music was added.

## J04 motion review

[Compare J02 with J04](../../artifacts/jim/J04/index.html) at normal speed, pause, turn or scrub. Hold B repeats the recoil and Play all starts at select. This draws the exported triangles and 60 Hz tracks on a fixed camera. Texture edges, actor travel, the ray in flight, effects and live transition timing require game context. The [short loop](../../artifacts/jim/J04/moves.gif) samples every third tick.

J03 and the reopened J04 export have identical actor data, all 62 animation files and the same match-size comparisons. I inspected sampled poses for **62 of 62 bound clips**, plus 12 inherited actions. That is partial visual coverage. Continuous normal-speed acting, an uninterrupted select-to-rematch sequence, and the timing of live joins are unreviewed. The following verdicts apply to the sampled poses.

| Group | Verdict | What I saw and what to test next |
| --- | --- | --- |
| [Six specials](../../artifacts/jim/J04/special.png) | Acceptable offline | The holster empties into a braced draw. The head leaves the collar and tracks the glove. From the side the rotor briefly foreshortens almost entirely, then comes back across the shoulders. Try held fire while landing, an interrupted snap and recovery under either ledge. |
| [Steps, crouch and turns](../../artifacts/jim/J04/feet.png) | Acceptable offline | The glance breaks the high guard. The worm rocks across the stop and lags the new facing. Check foot sliding on short reversals. |
| [Jump, fall and landing](../../artifacts/jim/J04/leap.png) | Acceptable offline | The back flip is clear. The elbows and neck open more after the rotor. Compare the post-spin knee bend with a normal landing. |
| [Ground attacks](../../artifacts/jim/J04/ground.png) | Needs work | The two gloves now come down to jab a short fighter. The high kick deliberately stays up. Forward smash still resembles a longer forward tilt. Try timing and spacing against a moving target. |
| [Aerials and five landings](../../artifacts/jim/J04/air.png) | Acceptable offline | The neutral split, back kick, upward glove and downward boot separate cleanly. Landing crouches look similar. Try early landings and Z-cancels. |
| [Pull and releases](../../artifacts/jim/J04/candidate/pairs.gif) | Needs work | The hand tracks the victim but a Jim mirror can overlap torsos on the catch. Check a small opponent escaping and an immediate re-grab. The fixture does not model flight. |
| [Presentation](../../artifacts/jim/J04/show.png) and [four suits](../../artifacts/jim/J04/suits.png) | Acceptable offline | Selection raises the gun, the wins use a pump or a wave, and defeat folds the neck into the collar. The white seams and pointed knees remain angular. Verify the portrait, HUD, stock colors and reselect on both ports. |
| [Inherited reactions](../../artifacts/jim/J04/inherited.png) | Needs work | The holstered gun stays with the hip on rolls, damage, tumble, tech, get-up, ledge, pickup, throw, screen KO and rebirth samples. The long head crosses the offline floor line in a roll. Check live root motion before changing it. Shield uses a dynamic slot and is unreviewed. |

## Rebuild

Use the locked environment from the checkout root. Pick a fresh version. `export` opens the saved scene, regenerates the model, suit pages, all bound tracks and the bolt, then builds and checks a private single-extra ROM. `style` replaces the authored pass from its retained base actions. Do not seed over the working scene. The extracted archives under ignored local storage are needed for the original mesh reference in the comparison. Restore them with `scripts/jim/source.py` from the supplied Downloads ZIPs if needed.

```powershell
$python = '.\.venv\Scripts\python.exe'
& $python -B scripts/heavy_resource.py --task 'Jim replay' --timeout 7200 -- $python -B -u scripts/jim/run.py J90 export
& $python -B scripts/heavy_resource.py --task 'Jim Dream Land' --timeout 7200 -- $python -B -u scripts/jim/battle.py J90
```
