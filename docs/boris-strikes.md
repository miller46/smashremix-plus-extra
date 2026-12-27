# Boris · Strikes 03

December 26 · [Play Strikes 03](../artifacts/boris-strikes/v3/BORIS-STRIKES-03-SRAM32.z64) · [Compare with R53](../artifacts/boris-strikes/v3/index.html) · [Down smash loop](../artifacts/boris-strikes/v3/sweep.gif) · [Front and side views](../artifacts/boris-strikes/v3/sweep.png) · [Receipt](../artifacts/boris-strikes/v3/receipt.json)

## What to try

Use a fresh **32 KB SRAM** save for this single-extra build. Keep R53’s 96 KB save and states separate. Cold boot with 8 MB RDRAM. R53 remains the daily full roster.

1. On Dream Land, put Kirby just in front of Boris. Down smash with the stick and A. Look for the knee coming up, a low front kick and a heel kick behind him. Move Kirby behind Boris and repeat. The two hits keep their original timing and damage.
2. Tap A, then try the rapid punches. Walk into a forward tilt for a front kick. Compare down tilt with down smash. Try up tilt and up smash right beside Kirby and underneath a platform.
3. Press Down B once past the throwing knife to select the open palm. That takes ten switches from the starting RCP90. Try Neutral B on the ground and in a short hop. A should still give punches and kicks. Down B once more wraps to the RCP90. Try getting hit during the switch.
4. Swap ports, lose a stock and rematch. Check the weapon, hand size, a grab and both throws. Report the opponent, facing and button sequence if a strike looks wrong or passes through.

The slap is a trial eleventh choice. It keeps one slightly enlarged open right hand (1.25×) while equipped. Neutral B swings once for 14% on ticks 11–16. The first ten selections retain their order. The old 2× palms stay out of the move set. All A attacks use Boris’s ordinary closed hands, even while the palm is equipped.

## Motion review

Compared the exported R53 Boris with Strikes 03 at a fixed camera scale. The [viewer](../artifacts/boris-strikes/v3/index.html) draws the native mesh and hand variants from decoded tracks, with a step control and a front view. It holds the last pose briefly between loops. Stage movement, blending, hit pause and the opponent are absent. These are offline frame observations. Match-speed timing and controller feel remain open.

| Actions | Review and verdict |
| --- | --- |
| [Down smash](../artifacts/boris-strikes/v3/sweep-frames.png) | All 51 side frames and selected front views. Acceptable offline. The left foot stays planted while the right foot strikes low in front on ticks 8–12, folds back under the hips and extends behind on 19–23. The torso leans into the rear strike. The guard returns before the arms drop. |
| [Three jabs, rapid start, loop and exit, dash attack](../artifacts/boris-strikes/v3/poses0.png) | Sampled entries, hits and exits. Acceptable offline. Closing the fists alone left the elbows wide and both legs lined up. The second take staggers the feet, tucks the spare arm and brings the next jab in from guard. Check the chain under rapid taps. |
| [Five forward tilts, up and down tilt](../artifacts/boris-strikes/v3/poses7.png) | Sampled. Acceptable offline. The raised knee leads each angled kick, with the low boot reaching shin height. The uppercut rises from a bend in the knees. |
| [Three forward smashes, up smash, neutral and forward air](../artifacts/boris-strikes/v3/poses14.png) | Sampled. Acceptable offline. The shoulder comes forward with the cross. The uppercut finishes above the head. Neutral air leads with a boot and forward air comes down across the body. |
| [Back, up and down air, three landings and Slap](../artifacts/boris-strikes/v3/poses21.png) | Sampled. Acceptable offline. The back heel, raised fist and stomp have different silhouettes. The palm sweeps across the chest. Forward and back air share a similar landing crouch. Check early landings and the air slap in motion. |

28 of 83 clips reviewed in this pass, with 991 exported pose samples across those clips. Sampled transitions include the jab handoff, the rapid loop and release, the two kicks and recovery, and the landing poses. Live blends and early interruptions remain open.

**Unreviewed** · The other 55 clips include movement, selection, entrance, throws, recovery, weapon actions, reactions and results. Getup and ledge attacks keep their old motion with ordinary fists and adjusted contact sizes. Their live reach still needs checking.

## Offline evidence

The scoped build has one extra at `0x4D`. Its SHA-256 is `9d035ba26b9b53e410aa69b1fe0e7db139d312f332b3feffef924922ae57e872`. No Project64, console, controller or full-roster result is recorded for this candidate.

| Check | Observed |
| --- | --- |
| [Compiled contacts](../artifacts/boris-strikes/v3/candidate/contacts.json) | 100 sampled cases against R53 Mario, Kirby, Jigglypuff and DK found overlap in the tested windows. Grounded attacks use close standing targets. Aerials search a range of relative heights and distances. Getups and ledges were excluded from this reach check. In the earlier build both uppercuts missed Kirby. Moving the inner contact under the leading elbow resolved both gaps. |
| [Script timing](../artifacts/boris-strikes/v3/candidate/interpreter.json) | 34 move scripts over 1,177 ticks, including three rapid cycles, jab continuation, landing routes, and repeated and skipped frames. |
| [Weapon and hand display](../artifacts/boris-strikes/v3/candidate/selector.json) | 11 selections, 44 ground and air entries, 1,012 draw callback checks. Both levels of detail, wraparound and interrupted switches passed. This checks the selected meshes and restoration of the hand pointers before graphics submission. |
| [Down smash](../artifacts/boris-strikes/v3/candidate/sweep.json) | Two Borises facing right against two Kirbys took separate swings on Dream Land. The front target took 16% on update 7 and the rear target took 14% on update 18. Both attackers returned to idle. Update counts start after move entry and differ from animation ticks. |
| [Down B and Neutral B](../artifacts/boris-strikes/v3/candidate/slap.json) | Starting from the knife, both switches committed to the palm on tick 6. The grounded slap hit Mario and Kirby for 14% apiece on tick 11 of the attack. Both attackers returned to idle with the palm equipped. |
| [Jab](../artifacts/boris-strikes/v3/candidate/jab.json) | A fresh simulated A press on each port opened with the first jab. Mario and Kirby each took 3% on update 5. |
| [Uppercuts](../artifacts/boris-strikes/v3/candidate/rise.json) | Up tilt dealt 11% and up smash dealt 18% to standing Kirbys at close range. The test stopped after both hits. |

The Dream Land checks run four fighters through the compiled game logic without graphics. Only the jab uses a simulated pad press. The other scenes invoke the move entry functions. Air slap entry and return were exercised in the script harness. Landing during a slap and airborne contact still need a match.

[32 focused tests passed](../artifacts/boris-strikes/v3/candidate/tests.log), including the legacy weapon registry and a new check that rejects a missing, truncated or corrupt slap clip and restores the previous package if its installation fails. An earlier broad run timed out at five minutes during the legacy missing-file and hash mismatch matrix. The legacy replacement rollback matrix had passed. The focused rerun also corrected the test import path for the display audit.

## Matched source

[The archive](../roster/boris-strikes/sources.json) identifies 133 inputs. The 39 files under [Boris](../roster/boris-strikes/Boris) overlay the pinned R50 package. They include later R53 fixes and the [editable scene](../roster/boris-strikes/Boris/boris.blend). The original rig, mesh, textures, profile and older takes are retained. New Actions start with `STRIKE_`. The existing shared checkout and the R53 ROM remain separate.

[Authoring](../scripts/boris/strikes/author.py) uses the supplied Boris rig and idle and jump poses. [Packaging](../scripts/boris/strikes/package.py) runs the regular humanoid pipeline on the whole set. [Finishing](../scripts/boris/strikes/build.py) preserves the pinned ledge, selection and keyboard fixes after export. The action table selects the original fists during A moves. The weapon table adds a non-projectile record with ground and air actions `0xEC` and `0xED`.

For a fresh build from the archive, use a new folder name and the locked environment. The stage step runs once per private workspace. Omit it if `artifacts/boris-strikes/scoped/workspace` already exists. The compile step writes the capture under `artifacts/boris-strikes/replay/candidate`. Reproducing the original review and contact tests also needs the local R53 captures.

```powershell
$python = '.venv/Scripts/python.exe'
& $python -B scripts/heavy_resource.py --task "Boris restore" -- $python -B scripts/boris/strikes/checkpoint.py restore replay
& $python -B scripts/heavy_resource.py --task "Boris assemble" -- $python -B scripts/boris/strikes/build.py replay stage compile
```
