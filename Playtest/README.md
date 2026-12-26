# Jack’s playtest builds

[Two-player playtest card](../output/pdf/fighter-playtest-card.pdf) | [Fighter polish checklist](../docs/fighter-polish-checklist.md)

**December 26 · [Play R53 with 35 extras](EXTRA35-20261226R53-RECOVERY-SRAM96.z64)** · [Match checklist and recovery review](../docs/recovery-r53.md) · [Compare the moves](../artifacts/recovery-r53/review/index.html) · [Project64 profile](../artifacts/recovery-r53/candidate/Project64.rdb) · [Offline results](../artifacts/recovery-r53/candidate/qualification.json)

**Try Achilles (11) against Scorpion (33) on Dream Land.** Tap A until the spear repeats, then release and try holding A. Walk off opposite edges, spend your last jump and try coming back with Up B. Switch to Kirby to check Scorpion’s straighter punches against a short fighter.

R53 improves recovery for Achilles, Blitz, Kamek, Mises and Scorpion. Blitz’s running A hits for 19%. Gyarados strikes earlier and curls in the air. Kamek is smaller with larger spells and a longer broom ride. Gengar has smaller stock icons. All 33 standard offline groups passed. Project64 and N64 play remain open.

**Back up your SRAM96 save and cold boot with 8 MB RDRAM.** R53 keeps R52’s 35 extras and save layout. Use the image beginning `35d89bd4`. Its 88.5 MiB size exceeds the builder’s 64 MiB console warning. Clippy remains in C01 with a separate save.

## Previous full roster · R52

**December 26 · [Play R52 — full roster](EXTRA35-20261226R52-CONTACT-SRAM96.z64)** · [Match checklist](../docs/contact-r52.md) · [Attack review](../artifacts/contact-r52-cpu/index.html) · [Compare Gengar](../artifacts/contact-r52-cpu/Gengar.html) · [Project64 profile](../artifacts/contact-r52-cpu/candidate/Project64.rdb)

**Try Gengar (21) against Mario, then Kirby.** Wait for the grin and raised paw, reverse out of a run, fly, land and taunt. Grab from close range, then try the [tongue swipe](../artifacts/contact-r52-cpu/Gengar-air.png) from a low hop. Check both sides, lose a stock and rematch.

R52 fixes eleven missed matchups across ten moves and keeps the six earlier contact fixes. It includes the Ken and Ryu CPU repair. [All 33 groups](../artifacts/contact-r52-cpu/candidate/qualification.json) and [seven CPU replays](../artifacts/contact-r52-cpu/candidate/cpu.json) passed offline. The Project64 rematch and N64 play are pending.

**Cold boot with 8 MB RDRAM.** Back up the SRAM96 save. The 35 extras use R51’s save layout. The 88.5 MiB image exceeds the builder’s 64 MiB console warning. Use the image beginning `ce36e81d`.

## Clippy playtest · December 26

**[Play C01 with 36 extras](EXTRA36-20261226C01-CLIPPY-SRAM96.z64)** · [Changes and controller checklist](../docs/clippy-c01.md) · [Project64 profile](../artifacts/clippy-c01/candidate/Project64.rdb) · [Offline results](../artifacts/clippy-c01/candidate/qualification.json)

Choose **Clippy, bonus 15** between Boris and Cloud. Face Kirby, throw an airplane and try a second throw before it disappears. Copy the move, trade shots, lose a stock and rematch. Check the sheet comes back for both players.

Cold boot with **8 MB RDRAM and a separate blank SRAM96 save**. C01 adds Clippy to R51 with the Ken and Ryu CPU fix. Use R52 above for the newer contact and Gengar changes. All 35 offline groups passed. Project64 and N64 play are pending. The image is 88.6 MiB, above the 64 MiB console warning.

## Previous full roster · R51

**December 26 · R51 crash warning** · Avoid CPU Ken and CPU Ryu. Level 10 Ken froze [this Project64 match](../artifacts/crash-r51-20261226/window.png) on Gym Leader Castle at 6:44. The attack selector also overflowed with Ryu’s table in an offline replay. R50 and the R52 candidate beginning `633dd28a` share the fault.

[R52 CPU results](../artifacts/contact-r52-cpu/candidate/cpu.json) · The corrected candidate `ce36e81d` passed all seven offline replays. [Crash details and live rematch checklist](../docs/cpu-attack-crash-r51.md).

**December 25 · [Play R51 — full roster](EXTRA35-20261225R51-POLISH-SRAM96.z64)** · [Changes and match checklist](../docs/polish-r51.md) · [Offline results](../artifacts/polish-r51/candidate/qualification.json) · [Project64 profile](../artifacts/polish-r51/candidate/Project64.rdb)

**Try Boris (14) against Gengar (21) first.** Hover for several seconds, then select Boris on each port. Check that he faces you through the glasses gesture. [Compare the two selection animations](../artifacts/polish-r51/Boris.html). Tap A with Gengar to check the 3% and 5% hits, lose a stock, then check the [new face and emblems](../artifacts/polish-r51/hud/index.html) after a color change and rematch.

R51 also revises Bomberman’s kick, Mundo’s reactions and Stout’s rear arm. Achilles still needs his fighter recordings. All 33 offline groups passed before the Project64 crash above. N64 play is pending.

**Cold boot with 8 MB RDRAM.** The 35 extra fighters use R50’s SRAM96 layout. Back up the save before testing. The 88.5 MiB image exceeds the builder’s 64 MiB console warning.

## Previous full roster · R50

**December 25 · [Play R50 — full roster](EXTRA35-20261225R50-UNIFIED-SRAM96.z64)** · [Changes, IDs and test results](../docs/unified-r50.md) · [Local receipt](../artifacts/roster-r50/candidate/qualification.json) · [Project64 profile](../artifacts/roster-r50/candidate/Project64.rdb)

R50 puts **Zangief Z10b, Blitz B08 with B06’s bigger football, Gyarados G5, Rodman P10 and Mises L7** in the same build as R49’s fixes. It has 35 extra packages. All 24 roster checks and five incoming fighter checks passed offline. Project64 and N64 play are pending.

**Cold boot with 8 MB RDRAM and a new, separate SRAM96 save.** The roster and save identity changed. Keep R49 saves and states separate. This 88.5 MiB image exceeds the builder’s 64 MiB console warning.

**Try Blitz (bonus 12) versus Skellington (34) first.** Grab, throw in both directions and jump after each release. Then try Gyarados (22), Mises (29), Rodman (31) and Zangief (40) in Tag Team. Lose a stock on each port, return to select, cycle past Zangief and rematch.

## Previous full roster · R49

**December 25 · [Play R49 — full roster](EXTRA34-20261225R49-CONTACT-SRAM96.z64)** · [Changes and match card](../docs/contact-r49.md) · [Offline results](../artifacts/contact-r49/final/candidate/qualification.json) · [Project64 profile](../artifacts/contact-r49/final/candidate/Project64.rdb)

R49 keeps the R48 roster and SRAM96 layout. It fixes Boris’s grab crash and throw direction, brings his upward attacks down to Kirby, and adjusts close contact for Sub-Zero, Scorpion, Dr. Mundo and Jack Skellington. [Compare the six strikes](../artifacts/contact-r49/final/poses-1.png). All 24 roster checks and five targeted four-player scenes passed offline. Project64 and physical N64 play are still open for R49.

**Start fresh with 8 MB RDRAM and a separate save.** The 88.4 MiB ROM exceeds the builder’s 64 MiB console warning. Avoid loading a state from an older build.

**Try Boris (bonus 14) versus Kirby on Dream Land.** Hold a grab, throw forward, then grab again and throw back. Make sure both players can jump afterward. At touching distance, try up tilt and uncharged up smash. On fresh targets, expect 11% and 18%. Then try a single jab as Sub-Zero (36) or Mundo (19) against Mario, and as Scorpion (32) or Skellington (33) against Kirby.

## Previous full roster

[R48](EXTRA34-20261224R48-LANDING-SRAM96.z64) · [Project64 match log](../docs/project64-stress-r46.md) · [Offline checks](../artifacts/landing-r48/candidate/qualification.json) · [Project64 profile](../artifacts/landing-r48/candidate/Project64.rdb)

**Avoid grabs with Boris on R48 (bonus 14).** In [three offline Dream Land tests](../artifacts/priority-review-r48-v1/boris.md), the game stopped as Boris pulled in Jigglypuff or Kirby, before the throw input. The ten Project64 matches below did not include Boris.

**Coming from R44?** The [expanded roster](../docs/roster-r45.md) adds Giant Dragonite, Kamek, Core, Stout and Tall. It also updates Achilles, Dr. Mundo, Scorpion and Sub-Zero. R48 fixes the airborne Down-B landing crash for Sub-Zero and stops Bomberman’s gloves and helmet ball from covering the arena.

**Start fresh in Project64 with 8 MB RDRAM.** Keep old saves and states separate. R48 uses SRAM96 and a different save layout from R44. Project64 wrote a 32 KiB save. The upper banks and physical N64 play remain unverified. The 88.4 MiB ROM exceeds the builder’s 64 MiB console warning.

**R48 regression test · two controllers on Meta Crystal.** Boot resets the rules to four stocks and items off. Set **VS Options → Item Switch → Appearance % → High**. Pick Sub-Zero (bonus 36) and Bomberman (13) against Gengar (21) and Kamek (22). As Sub-Zero, press Down-B just before landing. Check that play continues and the arena stays visible through a rematch.

R48 passed 24 offline checks. All 10 automated four-player Project64 matches across seven stages returned to character select, including the [level-9 CPU rematch](../artifacts/landing-r48/live/s02/result.png). Two-controller play remains open.

## Separate fighter tests · fresh 32 KB SRAM saves

**[Mises L7 · The Seminar](../artifacts/mises/seminar/L7/MISES-L7-SRAM32.z64)** · [Watch L5 vs L7](../artifacts/mises/seminar/L7/polish.gif) · [Scrub every action](../artifacts/mises/seminar/L7/index.html) · [Moves and checks](../docs/mises-seminar.md)

Cold boot with 8 MB and a separate **SRAM32** save. Pick Mises (**0x4D**) against DK. Jump off a high platform, double jump, then try a high Up B. Watch the book rock overhead and fold on landing. Charge down smash on either side of DK to test the low book sweep. Project64 and N64 play remain open.

[Blitz B08](../artifacts/blitz/finish/B08/BLITZ-B08-SRAM32.z64) reworks tilts, aerials, landings and smashes and keeps the larger football. [Rodman P10](../artifacts/rodman/foundation/P10/RODMAN-P10-SRAM32.z64) adds a larger ball, a floor slam and the original Hangtime name call. [Gyarados G5](../artifacts/gyarados/stadium/G5/GYARADOS-G5-SRAM32.z64) speeds up Hydro Pump. [Zangief Z10b](../artifacts/zangief/cyclone/Z10b/ZANGIEF-Z10b-SRAM32.z64) adds lariat steering and revises four attacks. These changes are outside R48.

<details>
<summary>Single-fighter matches, comparisons and checks</summary>

**Separate fighter test · [Rodman P10](../artifacts/rodman/foundation/P10/RODMAN-P10-SRAM32.z64)** · [P8b comparison](../artifacts/rodman/foundation/P10/index.html) · [Name call](../artifacts/rodman/foundation/P10/announcer.wav) · [Moves and checks](../docs/rodman-polish.md)

Cold boot with 8 MB and fresh **SRAM32**. Pick Rodman (**0x4D**) against Kirby on Dream Land. Test the 13% Down B slam from both sides, then try its diving version over the stage. Tap A three times. Compare the fall after a jump with the fall after an Up B dunk. Check the label and name call on select and the call again on a win. The opening jab and ground slam both connected against Kirby in a four-player offline test. Project64 and physical N64 remain open.

**Separate fighter test · [Blitz B08](../artifacts/blitz/finish/B08/BLITZ-B08-SRAM32.z64)** · [Compare 24 moves with B06](../artifacts/blitz/finish/B08/index.html) · [Checks and playtest](../docs/blitz-finish.md)

Cold boot with 8 MB of RDRAM and fresh **SRAM32**. Select Blitz **0x4D**. Compare the short forward tilt with the two-hand smash. Try the low sweep with P2 behind Blitz, then short-hop forward air and land down air on a platform. Project64 and N64 play are open.

**Separate fighter test · [Zangief Z10b](../artifacts/zangief/cyclone/Z10b/ZANGIEF-Z10b-SRAM32.z64)** · [Moves and review](../docs/zangief-cyclone.md) · [Compare all five changes](../artifacts/zangief/cyclone/Z10b/Playtest.html)

Use fresh **SRAM32** for this single extra fighter, ID **0x4D**. Tap B beside Mario, check the 22% landing, then jump and grab again from the opposite side. The full roster above uses a different save.

## Giant Gyarados · separate 32 KB SRAM save

[Play G5](../artifacts/gyarados/stadium/G5/GYARADOS-G5-SRAM32.z64) | [Moves and review](../docs/gyarados-stadium.md) | [G4 vs G5 water](../artifacts/gyarados/stadium/G5/specials.gif) | [Idle tail](../artifacts/gyarados/stadium/G5/tail.gif)

Choose Gyarados in the single bonus slot (0x4D). Dash, stop and check the tail through a full idle loop. Aim the faster Hydro Pump while drifting. Test the outer edge of Whirlpool and the rear scoop on Waterfall. This is a standalone test. Keep the full-roster save separate.

</details>

<details>
<summary>Previous rosters · R46 crash warning, R45 additions and R44 throws</summary>

**Use R48 for Sub-Zero and Bomberman.** In Project64, [R46](EXTRA34-20261224R46-STABILITY-SRAM96.z64) crashed on Sub-Zero’s airborne Down-B landing and Bomberman sometimes obscured the stage. R47 still crashed on landing and was withheld. R48 keeps the R46 roster and save layout. [Earlier stability fixes](../docs/stability-r46.md)

## Previous full roster · R45

**December 24 · [Play R45 — combined roster](EXTRA34-20261224R45-ROSTER-SRAM96.z64)** · [Fighter list and checks](../docs/roster-r45.md) · [Build receipt](../artifacts/roster-r45/candidate/qualification.json)

**Pick Giant Dragonite at bonus position 20**, between Dr. Mundo and Gengar. R45 adds Dragonite D7, Kamek K9 and the H04 trio of Core, Stout and Tall. Achilles A10, Dr. Mundo M09 and both N56 ninjas replace their R44 versions.

**Start fresh in Project64** with 8 MB RDRAM and a separate **SRAM96** save. Keep R44’s save and old states separate. The appender warns about the 64 MiB console limit. R45 is 88.4 MiB. Project64 and N64 play remain unverified. The intended EverDrive-64 PRO settings are **SRAM96** and **Start Game / STD**.

**First match** · Dragonite vs. Dr. Mundo on Dream Land. Try point-blank Up Smash, walk back and fire Hyper Beam. Trade throws and check that both players can jump. Switch Mundo to Achilles for the rematch.

## Previous full roster · R44

**December 24 · [Play R44 — full roster, throw fix](EXTRA29-20261223R44-THROWS-SRAM96.z64)** · [What changed and what passed](../docs/throws-r44.md)

**Switch from R43 to R44 for throws.** R44 fixes the freeze when **Scorpion 0x64**, **Sub-Zero 0x67**, **Achilles 0x4D** or **Dr. Mundo 0x56** tries to throw. Only four bytes changed. R43’s moves, damage and saves carry over. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**.

**Quick match.** Boot R44 fresh. On Dream Land, grab Sub-Zero with Scorpion, hold briefly, throw backward, then grab again and throw forward. Check that both players can jump after release.

The ROM’s SHA-256 matches the [offline results](../artifacts/throw-r44/candidate/qualification.json). R44 passed 504 throw inputs, 16 checks through release and the start of another grab, and 81 roster tests.

**The next checkpoint is a live retest.** Project64 and N64 checks remain open. To repeat the [Achilles back throw that froze A09](../docs/achilles-throw-crash.md), face left in Hyrule Castle Training Mode, grab Jigglypuff and flick right.

**Avoid throws with those four on [R43](EXTRA29-20261222R43-BORIS-SRAM96.z64), R42 and R6.** [Boris](../docs/boris-r43.md) passed the [throw audit](../docs/throw-audit.md) in all three. His selection twist and December 11 throw crash remain open. The original build, platform and direction are unknown.

</details>

## Original standalone builds for comparison

<details>
<summary>Dragonite, Base Human and Kamek matches and comparisons</summary>

R48 includes these fighters. The older builds below use their own saves and IDs. Use a separate **32 KB SRAM** save for [Dragonite D7](../artifacts/dragonite/stadium/D7/DRAGONITE-D7-SRAM32.z64) or [Kamek K9](../artifacts/kamek/K9/KAMEK-K9-SRAM32.z64). [Base Human H04](../artifacts/base-human/H04-input/H04/BaseHuman-H04-SRAM96.z64) needs its own **96 KB SRAM** save.

## Giant Dragonite · separate 32 KB SRAM save

[Play D7](../artifacts/dragonite/stadium/D7/DRAGONITE-D7-SRAM32.z64) | [D6 vs D7](../artifacts/dragonite/stadium/D7/compare.gif) | [Rear detail](../artifacts/dragonite/stadium/D7/hips.png) | [Motion viewer](../artifacts/dragonite/stadium/D7/index.html) | [Notes](../docs/dragonite-stadium.md)

Pick **Dragonite 0x4D** with a separate **SRAM32** save. Walk right up to Mario on flat ground and Up Smash without charging. Repeat against Kirby in both directions. Test jab, Up Tilt, Forward Smash and Down B from close range, then fire Down B from across the stage. Check the back of his hips during a turn and compare his height with Giga Bowser. The standing overlap checks passed offline. Project64 and hardware play remain open.

## Base Human · separate 96 KB SRAM save

[Play H04](../artifacts/base-human/H04-input/H04/BaseHuman-H04-SRAM96.z64) · [Compare H03 and H04](../artifacts/base-human/H04-input/H04/index.html) · [Full reel](../artifacts/base-human/H04-input/H04/complete.gif) · [Throw study](../artifacts/base-human/H04-input/H04/pairs.gif) · [Results](../docs/base-human.md)

Use a fresh **SRAM96** save for this roster. Pick **Tall 0x4F** and **Stout 0x4E** on Dream Land. Compare taunts, reverse a run, double jump backward and fast-fall. Try two jabs, a low kick, both hits of down smash and a down-air landing. Grab and hold, throw each way and grab again. Swap in **Core 0x4D** for the rematch. Watch hand contact and recovery on both sides. The three share 53 motions. Tall has his own taunt. Offline checks passed and live play is open.

## Kamek · separate 32 KB SRAM save

[Play Kamek K9](../artifacts/kamek/K9/KAMEK-K9-SRAM32.z64) · [Compare with K6](../artifacts/kamek/K9/index.html) · [Short reel](../artifacts/kamek/K9/motion.gif) · [Controls and checks](../docs/kamek.md)

**Kamek 0x4D** is the only extra fighter in this build. Try the new broomstick Up B from offstage, then Down B at close range. Fire Neutral B from across the stage and tilt up or down during the windup. Check his heels in idle and the hem when reversing a run. Kamek is 0x5A in R45. Live checks are open.

</details>

<details>
<summary>Achilles A10, Dr. Mundo M09 and the N56 ninjas · separate 32 KB SRAM saves</summary>

These three builds passed the new check offline. Start fresh, throw backward, grab again and throw forward. Check that both players regain control.

- [Achilles A10](../artifacts/achilles/redesign/throw-fix/A10/ssb64asm_extra.z64) · A09 froze on a [back throw against Jigglypuff in Project64](../docs/achilles-throw-crash.md).
- [Dr. Mundo M09](../artifacts/drmundo/embers/M09/ssb64asm_extra.z64) · Spinning cleaver, new fire and M08b’s throws. Avoid throws in M06 and the original M07.
- [Scorpion and Sub-Zero N56](../artifacts/n56/MK-COMBO-20261220-SRAM32.z64) · Avoid throws in N52 and N53.

### Dr. Mundo M09 · separate 32 KB SRAM save

[Play M09](../artifacts/drmundo/embers/M09/ssb64asm_extra.z64) · [Compare](../artifacts/drmundo/embers/M09/index.html) · [Half speed](../artifacts/drmundo/embers/M09/reel.gif) · [Cleaver and fire](../docs/drmundo-embers.md) · [Grabs](../docs/drmundo-grabs.md) · [Aerials](../docs/drmundo-aerials.md) · [Ground attacks](../docs/drmundo-ground.md) · [Movement](../docs/drmundo-movement.md) · [Specials](../docs/drmundo-specials.md)

Pick **Dr. Mundo 0x4D**. Watch the handle turn over as the cleaver travels. Down B should wrap around his waist, then cost 9% if left on for three seconds. In-game appearance and feel are open for Jack.

### Optional ninja test · separate 32 KB SRAM save

**December 20 · [Play N56 spear into uppercut](../artifacts/n56/MK-COMBO-20261220-SRAM32.z64)** · Scorpion **0x4D** vs. Sub-Zero **0x4E**. In [ten offline checks](../docs/mk-combo.md), P2 stayed stunned for 28 ticks after Scorpion could move again. As neutral B reels P2 in, flick up and tap A together. Have P2 mash jump. [Contact poses](../artifacts/n56/view/combo.png)

**Scorpion throw retest.** N52 and N53 reproduce the Achilles bug offline. [N54](../docs/mk-ring.md) removed the faulty callbacks for both ninjas. N56 passes the same check. Try both directions and grab again after release. The exact ROM for the original crash is unknown.

</details>

## Where work stands

The [four-player Tag Team loading and Hyrule Castle fixes](../docs/cu-fall-r38.md) still need hardware checks. Check whether Bomberman’s kicked bombs slow and explode too soon. His run reversals, throws and selection audio also await feedback.

<details>
<summary>Fighter checkpoints and next match checks</summary>

| Pass | Last checkpoint | Next stopping point |
| --- | --- | --- |
| Blitz | [B08](../docs/blitz-finish.md) only. Revised tilts, smashes, all five aerials and their landings. | Check the rear sweep, the wrap tackle and the first step after down air. |
| Rodman | [P10](../docs/rodman-polish.md) only. The larger ball still rebounds once on a missed dunk. | Try Down B, three taps of A and a missed Up B. |
| Zangief | [Z10b](../docs/zangief-cyclone.md) only. Steerable Down B, clearer missed grip, closer boots, revised sweep and neutral air. | Reverse the spin, then compare a missed B with a close catch. |
| Gyarados | [G5](../docs/gyarados-stadium.md) standalone. Faster jet, wider vortex, curling spray, corrected tail joints and larger attacks. | Check idle after a dash and a rematch. Test two overlapping sprays for slowdown. |
| Dragonite | D7 in R48 at **0x58**. Larger body, matching hip colors and a lower first hit on Up Smash. | Try a close Up Smash on Mundo and Stout. Check point-blank Hyper Beam, flight into Body Slam and the camera at the ledge. |
| Kamek | K9 in R48 at **0x5A**. | Recover on the broomstick and interrupt a spell against Dragonite. |
| Core, Stout and Tall | H04 in R48 at **0x54**, **0x6A** and **0x6C**. | Compare taunts and try grabs against one another. |
| Dr. Mundo | [M09](../docs/drmundo-embers.md) in R48 at **0x57**, with M08b’s grabs. | Check cleaver rotation and the rear fire arc while facing Dragonite. |
| Achilles | [A10 throw repair](../artifacts/achilles/redesign/throw-fix/A10/ssb64asm_extra.z64) · [Cue preview](../artifacts/achilles/redesign/voice/A09/index.html) · [Name and poses](../artifacts/achilles/redesign/polish/index.html) · [Taunt and wins](../artifacts/achilles/redesign/fury/index.html) · [Throws](../artifacts/achilles/redesign/throws/index.html) · [Aerials](../artifacts/achilles/redesign/air/index.html) · [Ground](../artifacts/achilles/redesign/ground/index.html) · [Specials](../artifacts/achilles/redesign/specials/index.html). R48 includes A10 at **0x4D**. The standalone ROM uses a separate 32 KB save. | **[A09 crashed on back throw](../docs/achilles-throw-crash.md).** Cold boot R48. In Training Mode at Hyrule Castle, face left, grab Jigglypuff, flick right. Try a forward throw and grab again. No confirmed live fallback yet. |
| Boris | R43 updates the name, glasses and 15 animations. The 155 Boris checks used full and isolated builds. | Compare his name with Blitz’s and check the jab on both sides of Kirby. The selection twist and facing, throws, point-blank Up A and HUD emblem still need work. |
| Scorpion | N56 in R48 at **0x67**. The spear leaves a longer opening for an uppercut. | Try both throws in R48. Compare a grab on standing Jigglypuff with one as she jumps. |
| Sub-Zero | N56 in R48 at **0x6B**. The two-handed ice ball, rising uppercut and longer slide carry over. R48 repairs the airborne slide landing. | Swap sides with Scorpion and repeat the throws. Try Up B during a fall. |
| Bomberman | R48 fixes the screen obstruction from his gloves and helmet ball. R29 expanded his attacks and grab and added a stock icon. | Try running A, forward and back air, a close grab and a long grab against shield. Check both throws and the new icon after a KO. |
| Cú Chulainn | R38 adds a descending guard and a distinct Up B fall and landing. | Check both descents and the first step after landing. R37 rapid A and up tilt feedback is still welcome. |
| Jack Skellington | R34 revises 19 movement clips, including both falls and the running turn. | Check a quick reversal, abrupt stop, long fall, air Up B and both landings. R33 eye and interruption checks remain open. [Notes](../docs/skellington-r34.md) |

[Stages for the rest of the roster](../docs/character-finishing-status-20261211.md) · [Playtest priorities](../CHARACTER_PRIORITIES.md)

</details>

<details>
<summary>Earlier ninja tests and comparisons · 32 KB SRAM</summary>

### Shared Mortal Kombat attacks

**December 20 · [Play N55 specials](../artifacts/n55/MK-ELEMENTS-20261220-SRAM32.z64)** · Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM**. Have P2 mash jump through a spear while P1 taps A on the reel-in. Swap roles. Try the ice ball, slide from farther out and use Up B after falling below the ledge. [Watch N54 and N55](../artifacts/n55/view/attacks.gif) · [Move notes](../docs/mk-elements.md)

**December 20 · [N54 throws and introductions](../artifacts/n54/MK-RING-20261220-SRAM32.z64)** · Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** and a save separate from R42. Confirm each fighter and listen for the name. Start with Scorpion, grab and hold, then throw each way. Miss, taunt, swap fighters and repeat. [Compare](../artifacts/n54/view/index.html) · [Watch](../artifacts/n54/view/attacks.gif) · [Notes](../docs/mk-ring.md)

**Avoid throws with either ninja in N52 and N53.** Scorpion crashed during a throw after the N53 handoff. The exact file and platform are unconfirmed.

**December 19 · [N53 landings, falls and Sub-Zero’s run](../artifacts/n53/MK-FLOW-20261219-SRAM32.z64)** · Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** with a save separate from R42. Land with the Up Air boot still high, then repeat as it retracts. Try all five aerials on both fighters. Compare the run into a knee and the drop after Up B. [Watch](../artifacts/n53/view/attacks.gif) · [Compare with N52](../artifacts/n53/view/index.html) · [Notes](../docs/mk-flow.md)

**December 19 · [Back Air and Down Air ROM](../artifacts/n52/MK-REAR-AIR-20261219-SRAM32.z64)** · Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** with a save separate from R42. Jump past the other player and kick back. Try the hammer fist just before touching down and repeat with a Z-cancel. [Full speed](../artifacts/n52/view/attacks.gif) · [Compare with N51](../artifacts/n52/view/index.html) · [Move notes](../docs/mk-rear-air.md)

**December 19 · [Tilts and dash knee ROM](../artifacts/n51/MK-TILTS-20261219-SRAM32.z64)** · Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** with a save separate from R42. Try the three standing kicks, elbow and low poke. Dash into a knee, then miss and turn around. [Full speed](../artifacts/n51/view/attacks.gif) · [Compare with N50](../artifacts/n51/view/index.html) · [Move notes](../docs/mk-tilts.md)

**December 19 · [Jump attack test ROM](../artifacts/n50/MK-AERIALS-20261219-SRAM32.z64)** · Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** with a separate save from R42. Double jump backward, then try Forward Air mid-tuck. Check Neutral Air on a short hop and Up Air under a platform. [Full speed](../artifacts/n50/view/attacks.gif) · [Compare N49 and N50](../artifacts/n50/view/index.html) · [Plan and checks](../docs/mk-air-plan.md)

**December 19 · [High punch and uppercut ROM](../artifacts/n49/MK-PUNCHES-20261219-SRAM32.z64)** · Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** and a separate save. Hold A, release on either hand, then compare quick and charged Up Smashes. [Full speed](../artifacts/n49/view/attacks.gif) · [Compare with the last build in silhouette](../artifacts/n49/view/index.html) · [Test notes](../docs/mk-punches.md)

**December 19 · [Two-player attack test ROM](../artifacts/n48/MK-ATTACKS-20261219-SRAM32.z64)** · Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** with a separate save. Tap A, hold A and release. Try the Up Smash uppercut, Down Smash sweep from both sides and Forward Smash roundhouse. [Full speed](../artifacts/n48/view/attacks.gif) · [Compare and scrub](../artifacts/n48/view/index.html) · [Test notes](../docs/mk-attacks.md)

### Separate Scorpion tests

**December 19 · [Scorpion guard and descent test ROM](../artifacts/n47/SCORPION-GUARD-20261219-SRAM32.z64)** · Pick **Scorpion 0x4D**. Use **32 KB SRAM** and a separate save from R42. Walk slowly, speed up, release to idle and repeat facing the other way. Jump, double jump and use Up B above a platform. [Compare the motion](../artifacts/n47/view/index.html) · [Test notes](../docs/scorpion-guard.md)

**December 19 · [Scorpion sprint test ROM](../artifacts/n46/SCORPION-SPRINT-20261219-SRAM32.z64)** · This build adds only **Scorpion 0x4D** to the base roster. Use **32 KB SRAM** and a separate save from R42. Run several strides each way, reverse and try running A. Watch the tighter arm swing and lower knees. [Compare the runs](../artifacts/n46/view/index.html) · [Test notes](../docs/scorpion-sprint.md)

[Sub-Zero’s offline body study](../docs/ninja-body-study.md)

Earlier 32 KB comparisons · [Phase 2 ROM](../artifacts/n45/SCORPION-PHASE2-20261219-SRAM32.z64) · [Motion](../artifacts/n45/view/index.html) · [Phase 2 notes](../docs/scorpion-phase-two.md) · [Phase 1 ROM](../artifacts/n44/SCORPION-PHASE1-20261219-SRAM32.z64) · [Poses](../artifacts/n44/view/index.html) · [Phase 1 notes](../docs/scorpion-phase-one.md)

</details>

<details>
<summary>Earlier full-roster builds and crash reports</summary>

- [R42](EXTRA29-20261219R42-NINJAS-SRAM96.z64) shares the [four throw freezes](../docs/throw-audit.md) with R43. It changed both ninjas’ hips and guards. The hood gap and angular hip crease remain open. [Notes](../docs/ninjas-r42.md) · [Offline results](../artifacts/n42/candidate/qualification.json) · [Before and after](../artifacts/n42/view/before-after.png) · [Rotate or hide the arms](../artifacts/n42/view/index.html) · [Hip profile](../artifacts/n42/view/profile.png)
- [R41](EXTRA29-20261219R41-NINJAS-SRAM96.z64) is the previous build for comparing idle silhouettes. [R41 notes](../docs/ninjas-r41.md)
- [R40](EXTRA29-20261219R40-NINJAS-SRAM96.z64) is the previous ninja build for comparing arms and posture. [R40 notes](../docs/ninjas-r40.md)
- [R39](EXTRA29-20261219R39-NINJAS-SRAM96.z64) establishes the ninja guards, forward knee guides and planted walk cycles. [R39 notes](../docs/ninjas-r39.md)
- [R38](EXTRA29-20261219R38-CU-TAG-CASTLE-SRAM96.z64) revises Cú’s falls, Tag Team allocations and Bomberman’s draw settings. [R38 notes](../docs/cu-fall-r38.md)
- [R37](EXTRA29-20261219R37-CU-RISING-SPEAR-SRAM96.z64) extended rapid A and added a rising spear up tilt. Jack reported four-player Tag Team and Hyrule Castle problems on hardware. [Notes](../docs/cu-rising-spear-r37.md)
- [R36](EXTRA29-20261219R36-CU-HERO-LIGHT-SRAM96.z64) introduced the human Ríastrad. Jack reported short bursts during continued A taps and a stiff up tilt. [Notes](../docs/cu-hero-light-r36.md)
- [R35](EXTRA29-20261218R35-CU-HOUND-SRAM96.z64) repaired the rapid-A crash path, increased neutral B launch and used a wolf form. [R35 notes](../docs/cu-hound-r35.md)
- [R34](EXTRA29-20261218R34-JACK-MOTION-SRAM96.z64) updated Jack Skellington’s movement. Repeated neutral A with Cú can crash R34. Use R42 to test it. [R34 notes](../docs/skellington-r34.md) · [Crash and repair](../docs/cu-hound-r35.md)
- [R33](EXTRA29-20261218R33-SKELLINGTON-SRAM96.z64) added Jack’s new look and idle. [R33 notes](../docs/skellington-r33.md)

- [R32](EXTRA29-20261218R32-CU-RIASTRAD-SRAM96.z64) added the Ríastrad and Irish roar. [R32 notes](../docs/cu-riastrad-r32.md)

- [R31](EXTRA29-20261218R31-CU-GAEILGE-SRAM96.z64) introduced the Irish calls and three victories. [R31 notes](../docs/cu-gaeilge-r31.md)
- [R30](EXTRA29-20261218R30-CU-SPEAR-SRAM96.z64) added the rapid jab and stronger charged spear. [R30 notes](../docs/cu-spear-r30.md)
- [R29](EXTRA29-20261217R29-BOMBERMAN-SRAM96.z64) widened Bomberman’s attacks and grab and added his stock icon. [R29 notes](../docs/bomberman-r29.md)
- [R28](EXTRA29-20261217R28-SCORPION-SRAM96.z64) lowered Scorpion’s spear and Flame Breath and changed Teleport Punch. [R28 notes](../docs/scorpion-r28.md)
- [R27](EXTRA29-20261217R27-CU-WATCH-SRAM96.z64) adds Cú Chulainn’s guard, spear salute and two-knock taunt. [R27 notes](../docs/cu-watch-r27.md)
- [R26](EXTRA29-20261217R26-NINJAS-SRAM96.z64) keeps Scorpion and Sub-Zero opaque through the visual test. [R26 notes](../docs/ninjas-r26.md)
- [R25](EXTRA29-20261217R25-CU-FLIGHT-SRAM96.z64) added Cú’s aerials and landing reactions. [R25 notes](../docs/cu-flight-r25.md)
- [R24](EXTRA29-20261217R24-CU-DUBAN-SRAM96.z64) added Cú’s standing A string, shield checks and smashes. [R24 notes](../docs/cu-duban-r24.md)
- [R23](EXTRA29-20261216R23-BOMBERMAN-SRAM96.z64) added Bomberman’s rounder model and facial acting. [R23 notes](../docs/bomberman-arena-20261216.md)
- [R22](EXTRA29-20261216R22-CU-CONTACT-SRAM96.z64) extended Cú’s Neutral B along the shaft for point-blank contact. [R22 notes](../docs/cu-contact-r22.md)
- [R21](EXTRA29-20261216R21-CU-CROSS-SRAM96.z64) added the tight guard and rear-foot pivot. [R21 notes](../docs/cu-cross-r21.md)
- [R20](EXTRA29-20261216R20-CU-FORD-SRAM96.z64) added the braid, rising backswing and changes to chariot starts on slopes and ledges. [R20 notes](../docs/cu-specials-r20.md)
- [R19](EXTRA29-20261216R19-CU-SPECIALS-SRAM96.z64) introduced the charged thrust, rising spear and updated chariot. [Move sheet](../artifacts/cu-r19/review/R19-Specials.png) · [R19 notes](../docs/cu-specials-r19.md)
- [R18](EXTRA29-20261216R18-CU-CHULAINN-SRAM96.z64) introduced Cú’s new body and guard and still uses the spear throw. [Model comparison](../artifacts/cu-r18/review/C%C3%BA%20Chulainn%20-%20R17%20and%20R18.png) · [Idle](../artifacts/cu-r18/review/IDLE.gif) · [R18 notes](../docs/cu-ulster-r18.md)
- [R17](EXTRA29-20261216R17-BOMBERMAN-SRAM96.z64) introduced Bomberman’s wider rising punch, new name call, glossy bombs and win/loss animations. [Motion comparison](../artifacts/bomberman/r17-review/v1/comparison.html) · [Name call](../artifacts/bomberman/r17-call/announcer-decoded.wav) · [Bomb comparison](../artifacts/bomberman/r17-review/v1/bomb.png) · [R17 notes](../docs/bomberman-results-and-up-air-20261216.md)
- [R16](EXTRA29-20261216R16-BOMBERMAN-SRAM96.z64) changed Bomberman’s [reach and throws](../docs/bomberman-reach-and-throws-20261216.md).

**Older crash reports.** Bomberman can crash R9 when reversing a run and R7 when stopping. R11 passed the reversal test. The archived December 7 v10 can overflow on character select. [Reversal and allocation checks](../docs/bomberman-stage-clear-20261215.md) · [R7 crash and R8 repair](../docs/bomberman-followup-20261213.md)

</details>
