# Jack’s playtest builds

**December 29 · [Play R54 with 40 extras](EXTRA40-20261229R54-ROSTER-SRAM96.z64)** · [Full notes and rebuild](../docs/roster-r54.md) · [Project64 profile](../artifacts/roster-r54/candidate/Project64.rdb) · [Offline results](../artifacts/roster-r54/candidate/qualification.json)

**Cold boot with 8 MB RDRAM and a fresh SRAM96 save.** Keep older saves and states separate. The save layout changed. The 92.7 MiB ROM exceeds the builder’s 64 MiB console warning.

R54 keeps the R53 roster and adds five fighters. Age of Empires stays separate. Cycle the bonus portrait with Z or R.

| New pick | Bonus | ID | Try in a match |
| --- | ---: | --- | --- |
| Cartman C05 | 15 | `0x53` | Finish three Down B gulps, try a spinning down smash, then check size after a KO. |
| Clippy C01 | 16 | `0x54` | Throw a paper airplane and check that the sheet returns. |
| Earthworm Jim J04 | 23 | `0x5B` | Tap B once, then hold for rapid fire. |
| Hulk H05 | 26 | `0x5E` | Try neutral B on the ground and in the air. Expect a grunt and clap, with the spoken word still missing. |
| Optimus Prime P05 | 34 | `0x69` | Use Down B to ram in truck form and again to unfold. |

**Two controllers on Dream Land.** Pick Hulk against Cartman. Interrupt a gulp, take a stock and return to selection. Rematch as Optimus against Jim and check that both players have control.

All 42 offline check groups passed on `5a39411c…`, including [four newcomers in one match](../artifacts/roster-r54/candidate/mixed.json) and [13 Tag Team lineups](../artifacts/roster-r54/candidate/tag.json). Project64 and hardware play remain open.

<details>
<summary>Previous full roster · R53 with 35 extras</summary>

[Play R53](EXTRA35-20261226R53-RECOVERY-SRAM96.z64) with its own save.

[Match checklist and recovery review](../docs/recovery-r53.md) · [Compare the moves](../artifacts/recovery-r53/review/index.html) · [Project64 profile](../artifacts/recovery-r53/candidate/Project64.rdb) · [Offline results](../artifacts/recovery-r53/candidate/qualification.json)

**Back up your SRAM96 save.** Cold boot in Project64 with 8 MB RDRAM. R50 through R53 share a save layout. If you last played R48 or R49, use a fresh save and keep older states separate. The 88.5 MiB ROM exceeds the builder’s 64 MiB console warning.

**Next checkpoint · two controllers on Dream Land.** Pick Achilles (bonus 11) against Scorpion (33). Tap A repeatedly for the spear flurry, then hold A to compare. Spend each fighter’s last jump offstage and check whether Up B reaches the ledge.

R53 gives Achilles, Blitz, Kamek, Mises and Scorpion more reach on Up B. Blitz’s running A now hits for 19%. Gyarados strikes sooner and curls in the air. Kamek is smaller, with larger spells and a longer broom ride. Gengar’s stock icons are smaller.

**All 33 offline check groups passed**, along with [seven Ken and Ryu CPU replays](../artifacts/recovery-r53/candidate/cpu.json). The ROM hash matches the receipt (`35d89bd4…`). Project64 and N64 matches remain unverified.

**Avoid CPU Ken and Ryu on R50 and R51, and Boris grabs on R48.** R53 includes fixes for the [level 10 Ken freeze on Gym Leader Castle in Project64](../docs/cpu-attack-crash-r51.md) and [Boris’s grab and throw crashes](../docs/contact-r49.md).

<details>
<summary>Coming from R48? What landed and what to check</summary>

| Fighter | Included in R53 | Next check |
| --- | --- | --- |
| Boris (14) | [Grab and throw repairs](../docs/contact-r49.md), revised upward attacks, [selection turn](../artifacts/polish-r51/Boris.html) and 007 emblem. | Hover, select and check that hips and head settle together. Throw Kirby both ways, then try Up A at his feet. |
| Bomberman (13) | [Kicked bombs](../docs/polish-r51.md) lose less speed. A late first kick gives an unarmed bomb at least one second of fuse. | Kick into a player early and late. Check contact and the detonation time. |
| Blitz (12) | [B08](../docs/blitz-finish.md) includes the larger football. R53 strengthens the shoulder charge and recovery. Down B is unchanged from R52. | Run into A, then repeat against a shield. Try Down B out of a run. |
| Scorpion (33) | [Straighter punches](../artifacts/recovery-r53/review/index.html#Scorpion-JAB_1) still reach short fighters. Up B travels faster. | Check both jab hits and try a low teleport back to the ledge. |
| Gyarados, Mises, Rodman and Zangief | [R50](../docs/unified-r50.md) added Gyarados and updated the other three fighters. | Try Zangief and Rodman low after the last jump, then Boris with one jump left. |
| Gengar and close attacks | [R52](../docs/contact-r52.md) revised Gengar’s motions and fixed eleven more missed matchups across ten attacks. | Try a low forward air against Kirby, then check the stock icons after a KO. |

[Two-player playtest card](../output/pdf/fighter-playtest-card.pdf) | [Fighter polish checklist](../docs/fighter-polish-checklist.md) | [Playtest priorities](../CHARACTER_PRIORITIES.md)

</details>

</details>

## Separate fighter tests · fresh SRAM32 saves

Cold boot each with 8 MB and its own blank 32 KB save. Each adds one fighter at **0x4D**. Project64 and N64 play remain open.

| Open a ROM | One check on Dream Land | Preview and notes |
| --- | --- | --- |
| [Cartman C05](../artifacts/cartman/C05/candidate/CARTMAN-C05-SRAM32.z64) | Try the belly bump, rising headbutt and spinning kicks on both sides. Spend your jump below the stage, then use Up B. Repeat after three gulps. | [Compare C04](../artifacts/cartman/C05/smashes.gif) · [Up B](../artifacts/cartman/C05/recovery.gif) · [Moves](../extra_characters/Cartman/README.md) |
| [Hulk H05](../artifacts/hulk/H05/candidate/HULK-H05-SRAM32.z64) | Tap B with the stick centered, then try it in the air. Watch for “THUNDERCLAP!” and listen for the grunt and handclap. The spoken line is still missing. | [Compare with sound](../artifacts/hulk/H05/thunderclap.html) · [Controls](../extra_characters/Hulk/README.md) |
| [Earthworm Jim J04](../artifacts/jim/J04/candidate/JIM-J04-SRAM32.z64) | Tap B, then hold for rapid fire. **Skip J02 and J03** due to the first-shot crash. | [Compare](../artifacts/jim/J04/index.html) · [Controls](../extra_characters/EarthwormJim/README.md) |
| [Optimus Prime P05](../artifacts/optimus/P05/OPTIMUS-P05-SRAM32.z64) | Try down smash with Mario behind you, then recover with the jets below each ledge. | [Compare](../artifacts/optimus/P05/changes.gif) · [Checks](../docs/optimus.md) |
| [Boris Strikes 03](../artifacts/boris-strikes/v3/BORIS-STRIKES-03-SRAM32.z64) | Down smash with Kirby in front and behind. Four match simulations passed. A broader installer test timed out. | [Kicks](../artifacts/boris-strikes/v3/sweep.gif) · [28 clips](../artifacts/boris-strikes/v3/index.html) · [Limits](../docs/boris-strikes.md) |

## Earlier Clippy test

**[Play C01 with 36 extras](EXTRA36-20261226C01-CLIPPY-SRAM96.z64)** · [Changes and controller checklist](../docs/clippy-c01.md) · [Project64 profile](../artifacts/clippy-c01/candidate/Project64.rdb) · [Offline results](../artifacts/clippy-c01/candidate/qualification.json)

Use a **separate blank SRAM96 save** and cold boot with 8 MB. C01 adds Clippy (bonus 15) to R51 with the CPU repair. R52’s contact pass and R53’s recovery changes are outside C01. Try a paper airplane against Kirby and check that the sheet returns after a copy and a rematch. All 35 offline groups passed. Live play is open.

<details>
<summary>Earlier builds and crash reports for R50 through R52</summary>

## Previous full roster · R52

**December 26 · [Play R52 — full roster](EXTRA35-20261226R52-CONTACT-SRAM96.z64)** · [Match checklist](../docs/contact-r52.md) · [Attack review](../artifacts/contact-r52-cpu/index.html) · [Compare Gengar](../artifacts/contact-r52-cpu/Gengar.html) · [Project64 profile](../artifacts/contact-r52-cpu/candidate/Project64.rdb)

**Try Gengar (21) against Mario, then Kirby.** Wait for the grin and raised paw, reverse out of a run, fly, land and taunt. Grab from close range, then try the [tongue swipe](../artifacts/contact-r52-cpu/Gengar-air.png) from a low hop. Check both sides, lose a stock and rematch.

R52 fixes eleven missed matchups across ten moves and keeps the six earlier contact fixes. It includes the Ken and Ryu CPU repair. [All 33 groups](../artifacts/contact-r52-cpu/candidate/qualification.json) and [seven CPU replays](../artifacts/contact-r52-cpu/candidate/cpu.json) passed offline. The Project64 rematch and N64 play are pending.

**Cold boot with 8 MB RDRAM.** Back up the SRAM96 save. The 35 extras use R51’s save layout. The 88.5 MiB image exceeds the builder’s 64 MiB console warning. Use the image beginning `ce36e81d`.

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

</details>

[Archive through R49 and earlier fighter tests](Archive.md) | [Local ROM archive](../artifacts/cleanup-r50-20261225/Playtests-through-R49.7z) | [How to restore an older build](../artifacts/cleanup-r50-20261225/README.md)
