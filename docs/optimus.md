# Optimus Prime · full pass

## P05 · December 26 · scoped revision

[Play P05](../artifacts/optimus/P05/OPTIMUS-P05-SRAM32.z64) · [P03 and P05 side by side](../artifacts/optimus/P05/changes.gif) · [Scrub all 62 actions](../artifacts/optimus/P05/index.html) · [Project64 profile](../artifacts/optimus/P05/candidate/Project64.rdb) · [Receipt](../artifacts/optimus/P05/candidate/handoff.json)

Optimus is the only extra. ID `0x4D`, 8 MB RDRAM, fresh legacy SRAM32 save. Keep R53 as the daily roster. SHA256 `b794834ecd7436faf6f10fd0f72f678f49b3b5b391cbfb5a47ca2b4a44cc76e3`.

### Playtest request and first revision

Jack saw a thread hanging from the axe, wanted more spectacle and recovery reach on Up B, disliked the down smash and wanted throws to carry farther. Keep parking, the extra ram, the right-handed taunt and the existing release timings.

* [P03 axe](../artifacts/optimus/P03/axe-study.png) exposed a split at the gold rim. At the center of the blade the orange face ended at 171 and the highlight began at 186, leaving a slot through the tip. Join those surfaces and close the sides. Compare both facings through the chop.
* [P03 launch and kicks](../artifacts/optimus/P03/boost-study.png) show the held uppercut and the two separate boots. Give the uppercut a windup, an accelerating thrust cue and exhaust on both boots. Keep the recovery input from truck form. Drop both fists into one grounded hit on either side while the boots stay planted.
* Test both throws at 0% against Mario with the same starting positions on Dream Land. Keep their damage at 10% and 12%. Measure horizontal travel for the same number of ticks from release. Compare Up B while stationary, falling and steering.

[P04](../artifacts/optimus/P04/candidate/build.json) compiled at 0x4D with SRAM32, SHA256 `779b105ee15d42e596a99fa5a4c6244dab48abc1eccf8803d6e181f229fc4304`. [Reject the stance](../artifacts/optimus/P04/boost-study.png). The boots sank 95 model units at impact because the leg solver still used the original hip positions. Keep the new axe, launch and throw tuning. Move the hip guides with the pelvis and draw the fists closer over the shoulders at charge.

### P05 motion and compiled checks

* [Axe from three angles](../artifacts/optimus/P05/axe-study.png) shows a wrist-mounted amber crescent with an unbroken edge on either facing. Every edge of the packed blade shell belongs to exactly two triangles. The strike still uses the same right hand and swing timing.
* [Down smash](../artifacts/optimus/P05/impact.png) plants both boots for a simultaneous front and rear slam. The raised guard at charge on 8 gives way to one low impact on 15. Each glove comes within six model units of the floor. The two boot joints each vary less than one unit on each axis over all 49 samples. A corner of rear shin armor dips roughly 30 units below the floor in the deep squat, similar to P03’s down tilt. The [compiled events](../artifacts/optimus/P05/candidate/contact.json) have two 16% fists and a 14% center in a single window on 15–19. Live shield, spacing and charge feel remain open.
* [Up B](../artifacts/optimus/P05/boost-study.png) winds the free arm back, extends the right fist and fires blue-white jets under both boots. A new synthesized ignition and turbine cue replaces the truck rev on this move. The [108 selection checks](../artifacts/optimus/P05/candidate/panels.json) include ignition on 7, full burn on 10, taper on 19 and cleanup on 23, landing or injury. The comparison GIF applies the measured vertical-input paths at one common scale and holds the final frame for reading. Its other moves and the scrubber stay in place. The footage uses packed meshes and poses, with no live sound, opponent or in-game effects.
* [Airborne travel](../artifacts/optimus/P05/candidate/recovery.json) integrates the ROM’s physics through tick 33 before special fall. Same inputs in both directions. From rest, vertical gain increased from 1,046.4 to 1,721.4 and forward travel from 599.4 to 827. Starting at −30 vertical speed, the gain rose from 866.4 to 1,541.4, with diagonal forward travel up from 868 to 903.2. These are game units. The fixture stubs transitions and does not test ledge pickup.
* [76 action routes](../artifacts/optimus/P05/candidate/routes.json), [release and capture](../artifacts/optimus/P05/candidate/grabs.json), [boot prerequisites](../artifacts/optimus/P05/candidate/boot.json) and [motion heap](../artifacts/optimus/P05/candidate/memory.json) passed. Seven package tests passed. Only BOOST and DSMASH changed among the 62 animation files. The P03 truck and thumb motions remain identical. This review focuses on the changed moves. The other manual checks below remain open.
* [Throw distance](../artifacts/optimus/P05/candidate/throws-distance.json) records two Optimus players throwing two idle Marios away from center on Dream Land. Each Mario started at 0%. Over 16 ticks from release, forward travel rose from 505.24 to 981.44 units (+94%) and back throw travel rose from 661.51 to 1,104.60 (+67%). Damage stayed at 10% and 12%, with release on replay ticks 38 and 40. The first inward trial failed the damage check when the victims collided for another 6% each. The [P03](../artifacts/optimus/P05/candidate/outward-before.json) and [P05](../artifacts/optimus/P05/candidate/outward-after.json) outward replays use identical positions and no assisted ports.
* [Truck replay](../artifacts/optimus/P05/candidate/drive.json) matched P03 across 77 ticks. Both trucks hit for 19%, parked and returned to idle.

**Next on controllers.** Cold boot P05 on Dream Land. Face both ways for the axe. Test each side of down smash and watch the rear shin at impact. Throw Mario from center in both directions. Use Up B from below each ledge and listen for the jets. Check pickup, steering and whether the new distance feels fair. Project64 and N64 play remain unverified.

## Original brief

Owner is the Optimus coordinator. Work stays in `scripts/optimus` and `extra_characters/Optimus` with a private scoped build tree. New fighter, no previous delivery or live report. R53 remains the separate daily roster.

Give the cab chest, twin stacks and blue helmet room to read before B. A protective leader keeps his head up through a stride, leads with a forearm guard and acknowledges his opponent with a right thumbs-up and a nod. A heavy machine plants his boots to brake, loads his chassis before a strike and locks the joints in a quiet salute.

Jack asked for lasting truck mode, a smashing truck and the big right thumb. Start with a ram on entry, sustained steering and parking, A for another commit and Down B to unfold. Give opponents a windup to jump and a brake to punish. Interruption returns the robot. Try a close-range energon axe on B and thrust-assisted rising fist on Up B. Both should be punishable on a miss. These controls and tuning are provisional.

First check the supplied robot and cab at match scale. Fit to the Base Human native contract. Build selection, entry, guard, movement, shield, basic combat and throws first. Then test fold, drive, impact, exit, the other specials, the A families, reactions, presentation and mirror play. Keep all emulator and hardware results separate.

## Source and playable checkpoints

The supplied [PC Devastation archive](<C:/Users/jack/Downloads/PC _ Computer - Transformers_ Devastation - Autobots - Optimus Prime.zip>) contains a Blender 2.75 Collada rig, robot, tractor and trailer sections, blur meshes and 46 PNGs. The DAE metadata says Blender User. Archive SHA256 is `3a7bf65bb514fd614cd4ba48c236ab0e9edfe8f9f9446bf191b9f759ce471da0`. No action clips or sound files came with it. The [source views](../artifacts/optimus/source.png) use face samples of the supplied colors. The retarget splits panels by skin weights, decimates them per joint, fits them to the 26-joint Base Human profile and bakes the texture samples into the vertex palette. Additional panels, face details, gloves, thumb, axe and lights are authored for this scale. The trailer, blur meshes and alternate textures are excluded. [Base Human](../extra_characters/_BaseHuman/README.md) supplies the native donor contract, original footwork and timing, common move rules and paired capture logic. The original ROM remains local.

| Scope | Evidence | Decision |
| --- | --- | --- |
| [P01](../artifacts/optimus/P01/candidate/build.json), 0x4D, SRAM32 | [First fit](../artifacts/optimus/P01/fit.png), 54 shared actions. SHA256 `d5eb9ddfaa6e5bad8f33455290bf1d169b5d2294c2d60d4c0f98d3e5fa368fe6` | Needs work. Fists obscure the chest, the stacks follow the raised arms and the cab loses its lower panels. Baseline only. Stock specials. |
| [P02](../artifacts/optimus/P02/candidate/build.json), 0x4D, SRAM32 | [Same framing](../artifacts/optimus/P02/fit.png) · [Specials](../artifacts/optimus/P02/detail.png) · [A and throws](../artifacts/optimus/P02/attacks.png) · [60 display choices](../artifacts/optimus/P02/candidate/panels.json). SHA256 `557728b60eb800a143e53ac643a3ba0baf7bbab33d097942405ab37c1d9db4a2` | Cab, visor, lower guard and right-thumb silhouette read in sampled poses. Compiled callbacks held each truck for 1,200 ticks with engine services trapped. Needs work at the low fold, shins, jab versus forward smash, forward air, down tilt and loss. |

**P02 review request.** Keep the hand, cab, steering and fresh A tap. Keep feet above the floor through the fold. Make the right smash load the hips, the forward air swing down and down tilt scrape low. Give the losing fighter a respectful clap. Compare the same clips in the packed viewer, then start two trucks beside Mario and Kirby on Dream Land.

## P03 · December 26 · previous playtest

[Optimus Prime P03](../artifacts/optimus/P03/OPTIMUS-P03-SRAM32.z64) · [Project64 profile](../artifacts/optimus/P03/candidate/Project64.rdb) · [Play the first fit beside P03](../artifacts/optimus/P03/index.html) · [Short reel](../artifacts/optimus/P03/roll-out.gif) · [Receipt](../artifacts/optimus/P03/candidate/handoff.json)

Only Optimus is added to Remix. ID `0x4D`, 62.5 MiB, 8 MB RDRAM, legacy SRAM32. Use a fresh save and cold boot. Keep R53 and its SRAM96 states separate. SHA256 is `746c538fcc69aa3d12325a9fe3df4f22659a827d32f05c50313d386269cb0994`.

| Input | What to look for | Response |
| --- | --- | --- |
| Down B on the ground or in air | The grille drops, the legs fold and the cab locks on tick 11. The first surge starts on 12. B can be released. | Jump the bumper or shield. A miss leaves him braking. |
| Truck | Left and right steer. Center parks indefinitely. Tap A for a fresh ram. Holding B through entry keeps the truck. | Steering alone has no hit. A fresh B or shield tap starts an 18-tick return to robot once the ram finishes. An interrupt that changes his action ends the form. |
| B as robot | An orange axe forms around his right fist, rises over his head and chops through the guard. | Step out and punish the recovery. |
| Up B in either form | Thrust into a rising punch, then special fall. | Cover his landing or meet him above the fist. |
| Taunt | A right thumbs-up held through a small nod and “Well done.” | No hitbox. |

### What I reviewed

* [Front and side](../artifacts/optimus/P03/fit.png) and [signature poses](../artifacts/optimus/P03/signature.png) use the reopened, exported geometry. The windshield, mouthplate and stacks survive the reduction to 1,556 robot triangles. The cab has a separate profile, bumper and six wheels. The last step of the fold is a display swap. The wheels stay rigid. Both thumb facings read best from the side.
* [Select through run](../artifacts/optimus/P03/study0.png) and [brake through fall](../artifacts/optimus/P03/study1.png) show a watchful head, guarded forearms and a deep planted stop. The held salute keeps the chest visible. The entry rises more quietly than the combat poses.
* [Landings, jabs and kicks](../artifacts/optimus/P03/study2.png) and [tilts, smashes and forward air](../artifacts/optimus/P03/study3.png) show a shorter jab, low right scoop, loaded right cross and a descending aerial. Up tilt and up smash still look similar at extension. Boot angles separate the three forward tilts. [Scheduled hit centers](../artifacts/optimus/P03/candidate/reach.json) put down tilt at height 93 against 352 for the lead jab. Check short opponents first. The axe starts overhead and the lower part of its arc needs a live spacing check.
* [Airs, landings and grabs](../artifacts/optimus/P03/study4.png) show the backward heel, rising fist, stomp, capture and forward launch. The landing poses share a close guard. [Back throw, specials and taunt](../artifacts/optimus/P03/study5.png) show the lower folded profile and the distinct fist, axe and thumb. The cab dips before the second ram. The tiny rocking at idle is subtle. [Results](../artifacts/optimus/P03/study6.png) use hand to chest, raised fist and applause with a bowed head.
* Review covers samples across all 62 packed clips, with a 60-tick viewer and a short reel. The player renders in place. P01 waits during specials it lacked. No complete live sequence from select through rematch was observed. Base Human still supplies footwork, kicks and throw foundations. Shield, evasion, reactions, tumble, tech, get-up, ledge, item, KO and rebirth remain inherited and visually unreviewed.
* Four paint choices, portrait, flash, HUD and stock icons are included. The shift, diesel and steel effects are synthesized. The placeholder announcer and acknowledgment use processed Microsoft David Desktop speech. Some swings retain the native effects. Live volume, pronunciation, name fit, mirrors, repeated selection and match performance remain open.

### Offline checks

The [77-tick Dream Land replay](../artifacts/optimus/P03/candidate/drive.json) started two Optimus fighters 370 units behind Mario and Kirby respectively. The fixture called Down B directly, ran the native match scheduler and invoked the display selector at sampled ticks. Each ram hit once for 19% at tick 12. Each cab traveled 936 units including braking and entered Drive at tick 46 with 0% damage. A mapped B press injected after tick 54 started Unfold. Both returned to idle at tick 72. Kirby was still falling when the replay ended. No graphics or device I/O ran.

* [Movement callbacks](../artifacts/optimus/P03/candidate/gearbox.json) retained two trucks for 1,200 ticks each with native transition and kinetic services stubbed. Covered both facings, steering, parking, air and ground changes, ram, unfolding, axe and boost. The brief scheduler replay and this longer isolated check answer different questions.
* [Routes](../artifacts/optimus/P03/candidate/routes.json) match all 62 animation binaries across 76 bindings. [Display selection](../artifacts/optimus/P03/candidate/panels.json) passed 60 costume and action cases. [Throw checks](../artifacts/optimus/P03/candidate/grabs.json) cover both facings, hold dispatch, attachment, release at 16 and 18 for 10% and 12%, cleanup and next search. [Boot prerequisites](../artifacts/optimus/P03/candidate/boot.json) and [motion heap](../artifacts/optimus/P03/candidate/memory.json) passed. The heap requirement is 10,992 bytes.
* The combined job retained a P02 audit failure. That check compared the original model with the post-appender model. P03 compared the two ROM resources with the final appender bytes and passed. P03 assembly, checks, replay and the separate handoff succeeded. The installed package has a three-test regression suite.

**Original P03 checklist.** Project64 and N64 remain untested. On Dream Land start with Optimus against Kirby, about half a robot height apart. Down B through Kirby, release B and park, reverse, tap A, then B and taunt. Repeat into shield and jump. Swap ports and try two colors. Have P2 interrupt a truck or taunt, grab, KO and rematch. Check both ledges with Up B, offstage steering, low jabs, axe reach, aerial autocancel and Z-cancel into shield. Preserve indefinite parking and the big right thumb. Prioritize any control loss, incorrect render or lingering equipment.

### Rebuild from this checkpoint

The [installed package](../extra_characters/Optimus) includes the saved scene, 26-joint profile, bindings, display offsets, matched motion, sound, moves and manifest. The [pipeline](../scripts/optimus/pass_prime.py) uses a private workspace. Choose a fresh version for each build. `installed` compiles the matched package, `reopen` re-exports the installed Blender scene and `author` regenerates from Jack’s archive and choreography. The [playtest wrapper](../scripts/optimus/playtest.py) uses the preserved P03 candidate for physics comparisons. The two export modes also regenerate the viewer. Run from the project root in the locked checkout.

```powershell
.venv/Scripts/python.exe -m unittest -v tests.test_optimus
.venv/Scripts/python.exe scripts/heavy_resource.py --task OptimusBuild --timeout 7200 -- .venv/Scripts/python.exe -u scripts/optimus/playtest.py P06 installed
.venv/Scripts/python.exe scripts/optimus/handoff.py P06
```
