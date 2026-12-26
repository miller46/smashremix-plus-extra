# Blitz finish pass

## B08 · Line play, aerials and landings

**[Play Blitz B08](../artifacts/blitz/finish/B08/BLITZ-B08-SRAM32.z64)** · [Compare with B06](../artifacts/blitz/finish/B08/index.html) · [Tilts](../artifacts/blitz/finish/B08/Tilts.gif) · [Aerials](../artifacts/blitz/finish/B08/Aerials.gif) · [Smashes](../artifacts/blitz/finish/B08/Smashes.gif)

Use 8 MB of RDRAM, fresh **SRAM32** and Blitz **0x4D**. This build adds Blitz to the base roster for a separate test.

### What changed

B06 often held a tilt at full extension. Several aerials shared the same running pose. His high knee, wide arm swing and lifted back foot made the smashes feel light. The focus here was to put more of the tackle in the legs and shoulders. B07 changed 24 actions. B08 gathers the first step of the cut block over five ticks, guides both knees through the down-air kick and lifts the lead cleat on the way up from landing.

| Move | Motion review against B06 | Try in a match |
| --- | --- | --- |
| Five forward tilts | A short club comes down across the opponent’s hands. The far elbow stays in tight. | Angle high and low at the edge of a shield. |
| Up and down tilt | The rip starts under the pads and clears the helmet. From a three-point stance, he reaches for an ankle and yanks back. | Tap up under a platform. Hold down, attack twice and release. |
| Five forward smashes | Both palms drive through the block. The staggered feet stay under him as he leans into the second push. | Compare a low tilt with a low smash from the same spot. |
| Up and down smash | He breaks through with both fists, then absorbs the landing. The cut block turns low with the spare glove covering his ribs. | Try a jumping target and a target directly behind Blitz. |
| Neutral and forward air | He braces behind his forearm like a ball carrier. On the dive he leads with the pads, wraps both arms and braces for the turf. | Short hop into P2’s shield and repeat from a full jump. |
| Back and up air | The helmet turns ahead of a blindside backhand. He reaches with one glove for a high interception and tucks it to his chest. | Reverse the jump direction, then try up air into a platform landing. |
| Down air | He draws his feet up, kicks them out and drops his hips into a seat-first spike. | Compare a hit just off the ledge with a low landing on stage. |
| Five aerial landings | Each carries the direction of its attack through the first few ticks. The knees take the weight and the hands reset to guard. | Land early and late, then turn or jab on the first free frame. |

### Evidence and limits

The [viewer](../artifacts/blitz/finish/B08/index.html) decodes the B06 and B08 animations at the same scale. Orange marks active frames. Each landing example cuts to the landing motion four ticks after the hit window. The game determines the actual cut. Check the side view for reach and switch to the front to see the arms wrap.

The offline review supports keeping all 24 revised actions. The two-hand extension and staggered plant give forward smash a heavier impact. The short tilts move through contact. The front view makes the wrap tackle easiest to read. On down air the biggest one-tick turn of the trailing boot fell from 132° in B07 to 16° in B08. The low glove on down smash reaches about 298 model units behind the fighter while the hit is active.

I reviewed the side and front poses at the same scale and checked the exported paths against the timing markers. The viewer ran 11 sequences and 24 individual clips at the nominal rate in a desktop browser. All ten verification groups, nine new motion tests, five earlier power tests and 17 regression checks passed. These are offline results. Game speed under hitlag and the feel of returning to control need a match.

The remaining 49 animation packets, model, football and move scripts match B06. Damage, active ticks, landing flags and durations are unchanged. Hitboxes attached to moving joints travel with them. Reach and live landing transitions still need a two-controller check in Project64 and on hardware. Unchanged movement, specials, throws, selection and end screens did not get another visual review.

[Authoring script](../scripts/blitz/contact.py) · [Motion tests](../tests/test_blitz_contact.py) · [Verification](../artifacts/blitz/finish/B08/verify/validation.json) · [Comparison checks](../artifacts/blitz/finish/B08/contact-checks.json) · [Regression checks](../artifacts/blitz/finish/B08/finish-checks.json)

B08 SHA-256 `2e2a4d898cfe8d43960ba9ee77557c63f33668b03766ce61bc9c3ad0451c677c`

## B06 · Smash attacks and a larger football

**[Play Blitz B06](../artifacts/blitz/finish/B06/BLITZ-B06-SRAM32.z64)** · [Compare with B04](../artifacts/blitz/finish/B06/index.html) · [Smash reel](../artifacts/blitz/finish/B06/Smashes.gif) · [Neutral B reel](../artifacts/blitz/finish/B06/Football.gif)

Cold boot this single-fighter build with 8 MB of RDRAM and fresh **SRAM32**. Select **Blitz 0x4D**. R48 remains the daily roster.

The B04 up smash held a two-handed reach for its entire eight-tick hit window. Forward smash read like a longer tilt. Down smash changed direction without much commitment from the feet. B05 gave each a distinct windup and follow-through. I saw the front boot creep on the angled drives and the rear sweep peak too late. B06 corrects the plant and brings the spin around during the hit.

| Move | B06 review against B04 · all four groups passed offline | Try it with two controllers |
| --- | --- | --- |
| All five forward smashes | Blitz lifts the lead knee, stamps, drives one palm through the block and catches his weight. The boot stays within 1.3 model units on each axis from plant through the last hit. | Charge and release high and low at the edge of P2's shield. |
| Up smash | He sinks, drives the opposite knee up and swats at a field goal with one hand. The glove arcs behind the helmet before the landing. This is a pose change within the existing grounded move. | Have P2 jump over the helmet. Check the rear edge of the swat and the first step out. |
| Down smash | The low glove sweeps past the knees and reaches behind him before the hit ends. The spin steps out into his normal guard. | Stand just behind Blitz, then shield at point blank. Check both facings. |
| Ground and air Neutral B | The football is twice the original scale on the hand and in flight. The throwing arm opens to keep it clear of the helmet. | Compare the grounded and short-hop passes into a shield, an incline and a reflector. |

### How the moves play

The ball's stage and attack radii follow the centered model. Both grow from 49 to 94 units. The ball still releases on tick 12 at about 400 units high and 250 forward, travels at 140 units per tick and deals 9%. The smash hitboxes follow the gloves, so changes in reach matter. The original hit timers, damage and recovery lengths remain intact.

### Offline review

All 10 verification groups passed, including 78 tests. The 17 previous finish checks and 5 new motion and football tests passed too. The viewer played all 11 clips without errors in a desktop browser. I also checked the layout at phone width.

The [comparison](../artifacts/blitz/finish/B06/index.html) shows all nine revised motions side by side on the same clock. The side view estimates the first few ticks of flight. Front view shows the grip. Sampled poses, the decoded paths and the timing checks show a clean plant, an overhead arc and a low sweep that reaches both sides during contact. The other 64 animation packets match B04. They weren't visually reassessed. Native charge holds, knockback, hitlag, terrain and two-player feel remain open in Project64 and on hardware.

[Build verification](../artifacts/blitz/finish/B06/verify/validation.json) · [Change checks](../artifacts/blitz/finish/B06/power-checks.json) · [Regression checks](../artifacts/blitz/finish/B06/finish-checks.json) · [Packed ball and motion tests](../artifacts/blitz/finish/B06/power.log)

[Power poses and ball fit](../scripts/blitz/power.py) were applied in Blender to B04 and then B05. All 196 prior Actions survive in the 211-Action scene. Use the saved bindings to choose the current take. The held football and projectile share the same 48 triangles and original texture. The serializer centers the projectile separately to keep its spin on axis.

B06 SHA-256 `792dbfc415ec87aa7d65b003804e99c565a4c9748d2c88029f10f76202b13676`

## Previous full pass · B04


**[Play B04](../artifacts/blitz/finish/B04/BLITZ-B04-SRAM32.z64)** · **[Compare R46 and B04](../artifacts/blitz/finish/B04/index.html)** · [Six sequences](../artifacts/blitz/finish/B04/Blitz.gif) · [Down B travel estimate](../artifacts/blitz/finish/B04/Tackle.gif)

Single extra fighter **0x4D**, **SRAM32**. This is a separate test from the daily roster. Open the comparison viewer locally with its adjacent frame folders intact. Start on Down B and pause at the launch, then try the down-input and rapid-A sequences.

## What to keep

Blitz is a linebacker who thinks he can play quarterback. P2 should see the wide pads, staggered feet and weight over his toes before he throws a football. The legs load before he changes direction, push through a tackle and settle into a three-point stance on entry. The helmet scans during a lull, leads the shoulder check and drops when he has to applaud the winner.

The supplied arcade mesh, helmet, rig, four uniforms, menu art, name **Blitz**, run and running A already sell the character. Keep those. Keep Neutral B as the pass, Up B as the interception and Down B as the spear. Leave run speed alone so the smaller jump can be judged in isolation. A ball-carrying stiff arm or moving the tackle to B and putting a defensive spin on Down B remain separate gameplay experiments.

## Assessment and plan

The starting point is [R46](../Playtest/EXTRA34-20261224R46-STABILITY-SRAM96.z64), full roster slot 0x4E. The December 11 report did not identify a ROM hash. All 122 files in the starting package matched the roster receipt. The 73 bound animation streams matched the ROM and the previous Ground93 export. Later private studies were outside that build. Positions below are model units on the original rig, before the game moves the fighter across the stage.

| Priority | What stood out in R46 | What to try |
| --- | --- | --- |
| 1 · Down B | Both feet were already raised and about 400 units behind the body as speed engaged on tick 9. The recovery was worth keeping. | Load the legs, drive the shoulders over planted cleats and peel off into the existing dive. Keep the grounded push-up. Recover in the air without pushing against an invisible floor. |
| 2 · Down and rapid A | Held down was one frozen shoulder-charge pose. The second jab borrowed a low elbow take and dropped the pelvis to 85 at contact. | Give crouch a moving stance, keep both jabs up, put the low reach on Down A and connect the chain at its first legal continuation. |
| 3 · Movement | Post-interception fall barely moved. Jump height and braking exaggerated the change of direction. | Use separate ordinary and helpless descents, absorb landings and reduce the two jump impulse terms from 0.92 and 22.08 to 0.88 and 21.12. That is 4.35% less impulse. Measured height and feel still need play. |
| 4 · Attacks and defense | The five aerial landing packets matched. The throw pair looked like variants of passing a ball. | Separate air silhouettes, landings and throw directions. Check low contact, overhead reach, get-ups, turns, guard, rolls and both ledge attacks against the same rig. |
| 5 · Acting | Selection was quiet. The losing pose looked suspended. The menu used the generic call. | Check the pads on select, break from the line at spawn, thump the pads on taunt, signal touchdown on a win and give a reluctant two-beat clap after losing. |

## Build decisions

- **B01** isolated the spear. The first pose solver used the parent's rest transform and let the boots sink. Retire this build.
- **B02** used the posed parent, corrected the push-off and added the movement and ground attacks. A view of all four squat ticks showed a jump straight to an overhead reach. Spread the extension into takeoff without adding startup.
- **B03** adds that takeoff, both aerial and grounded special transitions, all air attacks, grabs, turns, defense, presentation and audio. The three victory routes share one touchdown celebration. The loss and selection have their own loops.
- **B04** corrects the first complete review's weakest poses. A lifted foot crossed the helmet during neutral air, and back air reached just 108 units behind the hips. Rebuilt the stance from the legs up, gave forward and backward jumps opposite lead knees, moved the low glove toward the turf and extended the rear sweep. Rechecked all affected transitions.

The announcer edit joins short sounds from the local Remix announcer bank. The pad knock is a new Sound take, trimmed and converted to 16 kHz VADPCM. Listen for a short, sharp final consonant on the name and two separate pad hits on taunt. Inherited Captain voice clips stay muted.

## Offline review

[Build checks](../artifacts/blitz/finish/B04/verify/validation.json) · [Pose, event and audio checks](../artifacts/blitz/finish/B04/finish-checks.json) · [Matched comparison](../artifacts/blitz/finish/B04/compare.png)

All 73 installed animation streams were decoded over 2,428 ticks. I sampled all 73 at match scale. The 71 changed clips kept every duration and event marker. The export covers 83 matched files. Its largest reported rotation and translation errors were 0.0021 radians and 0.125 model units. All eight loop endpoints closed. The largest joint gap across 40 tested transitions was 0.396 units after rounding up.

At launch the boot joints are now 20 and 22 units high, compared with 127 and 104 in R46. The second jab's pelvis is at 342 instead of 85 on tick 6. During neutral air the minimum vertical gap from cleats to helmet joint is 237. Back air keeps the striking glove at least 306 units behind the origin throughout its hit window.

**ROM SHA-256** `99e22acabc2dc5ffc573ea093ec5329e57a1c376cdac4ac870fa0148faff750e`

[The viewer](../artifacts/blitz/finish/B04/index.html) plays individual motions and 11 illustrative sequences at a nominal 60 ticks per second, with slower playback, single stepping and 12 alternate front views. It uses the saved textured mesh. The in-place camera keeps the same scale for both versions. The browser loaded every clip and [played ten at nominal speed](../artifacts/blitz/finish/B04/playback.json). It skipped some frames under load. Use single stepping to check a specific pose. The separate Down B projection assumes level ground and uninterrupted travel at 76 units per tick from launch to brake. The joins use boundary poses and the earliest continuation flags. The live game can transition at different times.

| Group | Evidence and verdict | Still to check |
| --- | --- | --- |
| Spear, pass, interception | **Acceptable offline** for the sampled acting. Both feet stay low while the pads drive forward. Ground launch and brake stay at 9 and 26. The release stays at 12. The helpless drop opens the arms. | Tackle perceived speed in motion, hitlag, slopes, ledge transitions and close passes against short P2. |
| Idle, walk, run, brake, turns, crouch, jumps, falls, landings | **Acceptable offline** for the sampled acting. Lower body reads more clearly. Held down shifts weight. Grounded feet and the lead knee distinguish a jump from another catch. | Three walk speeds share one take. Check consecutive reversals, footing, short-hop height and repeated landings. |
| Ground attacks | **Acceptable offline** for the sampled poses. The second jab now reaches from standing. Down tilt reaches under the guard. Running A and the run are byte-identical to R46. | Confirm rapid taps, low shield and charge timing. Check all forward angles at close range. |
| Air attacks and landings | **Acceptable offline** for the sampled silhouettes. The rear glove clears the trailing boot, the forward dive leads with the pads and down air drops the hips. The five landing clips now differ. | Check rising, falling, auto and Z-cancel routes and the next input. |
| Capture and throws | **Unreviewed** for live pairing. The [mirror projection](../artifacts/blitz/finish/B04/pair.png) uses the compiled Thrown2 clip with its root at the right hand, one victim tick per throw tick. The forward shove and backward heave separate at ticks 20 and 22. | The projected partner starts feet-up. Check the first grip, hold, escape, orientation and both controls. The projection omits floor correction, the live victim clock and flight. |
| Guard, rolls, get-ups and ledge attacks | **Acceptable offline** for sampled body poses. Guard covers the face and the rolls turn under the pads. The shield controller samples its separate pose resource. | Native roll travel, ledge heights, shield angles and the actual change of facing. |
| Selection, entry, taunt, win, loss | **Acceptable offline** for sampled acting and decoded audio. The front view shows the two pad taps and the clap most clearly. | Menu camera, final sound mix and interrupted taunts. |
| Inherited hurt, tumble, tech, item, KO and rebirth motions | **Unreviewed**. These compatibility states are outside the 73 owned slots. | Play through damage, a KO, respawn and rematch. |

All 10 verification groups passed. They include 78 automated tests, 18 of which exercise the compiled runtime. All 17 focused pose, timing, jump and audio checks passed too. The canonical InputDelay source matched.

This is a sampled artistic assessment. The checks cover all packed tracks, but live pacing, both players' control and hardware performance remain open. No manual emulator or N64 result is claimed.

## First match for two people

Use 8 MB RDRAM, a separate fresh **SRAM32** save and a cold boot. Start with **Blitz vs. Mario on Dream Land**. Keep old states and the roster save separate.

1. Pick Blitz, listen for the name and cycle the four jerseys. Hold down for two seconds, let go and tap A three times. Try Down A separately. The jab chain should keep the pads up. Only Down A should go for the shins.
2. Try Down B from a standstill beside a stage marking. Repeat into a shield, past P2 and off the edge. Watch the cleats at launch and try jumping immediately after recovery. Compare with running A.
3. Short hop, double jump, use back air on the way down and land. Then try Up B offstage. Look for a readable change to the helpless fall and a clean first step on landing.
4. Pass the football, get interrupted, then throw it again. Grab in each direction, switch ports and verify both players can move and re-grab. Interrupt the taunt, finish a match and swap the winner for the rematch.

## Source and repeatability

Choose the saved Action named by [the bindings](../extra_characters/Blitz/animation_sources.json). Suffixes distinguish revisions. The file keeps all 93 starting Actions, intermediate tries and the final edits. The untouched Ground93 receipt moved from `owned_source.json` to `ground93_source.json`. Its fixed 93-Action reproduction path describes that historical scene. The normal saved-scene exporter owns this larger set. Use [the authoring guide](../extra_characters/Blitz/README.md) to export model, animation and event data together.

The Blender work in [finish.py](../scripts/blitz/finish.py) was applied in order, each time to a copy of the preceding checkpoint. [finish_audio.py](../scripts/blitz/finish_audio.py) documents the local sound edits. A normal build uses the saved scene and the two checked-in AIFCs directly. [check_finish.py](../scripts/blitz/check_finish.py) takes the local checkpoint directory with the captured build pointer and matching `File.asm`, plus an output JSON path. Run it and the existing `verify_candidate.py` under the shared resource lease. Keep generated previews and ROMs local.
