# R48 · Project64 stress test · December 24

[Play R48](../Playtest/EXTRA34-20261224R48-LANDING-SRAM96.z64) · [Project64 profile](../artifacts/landing-r48/candidate/Project64.rdb) · [Match details](../artifacts/landing-r48/live/summary.json) · [Offline checks](../artifacts/landing-r48/candidate/qualification.json)

**I reproduced a fatal error in R46.** On Meta Crystal, landing during Sub-Zero’s airborne Down-B could stop Project64. R48 fixes the landing and a separate fault that let Bomberman’s gloves or helmet ball cover the entire arena. It retains the same roster, moves, fighter IDs and save layout as [R46](stability-r46.md).

R48 finished **10 consecutive four-player matches on seven stages**. Each returned to character select, including the replay of the exact level-9 CPU matchup that had stopped R47. I observed 60 airborne slides and 24 direct returns to standing across all four ports. None of 690 sampled R48 frames showed the obstruction. The [last ten entries in the match log](#match-log) cover this ROM.

## Reproduction and repair

1. The first [12 R46 matches](../artifacts/stability-r46/live/summary.json) finished. They exposed an intermittent screen obstruction. A private test build, R47, fixed the rendering. Its [first eight matches](../artifacts/billboards-r47/live/summary.json) finished, including an eight-minute level-9 match with 40 KOs. **R47 was withheld** after the following crash.
2. On Meta Crystal, Bomberman, Gengar, Sub-Zero and Kamek fought at level 9. With [1:30 left](../artifacts/billboards-r47/live/b09/stop.png), Project64 reported [a fatal error](../artifacts/billboards-r47/live/b09/error.png). The last game state showed player 3 in Sub-Zero’s airborne slide.
3. Back on the unmodified R46, I controlled Sub-Zero on port 1 against three CPUs. Jumping and pressing Down-B late in the descent on Meta Crystal produced [the same error](../artifacts/stability-r46/live/trigger3/fatal.png). The [last image](../artifacts/stability-r46/live/trigger3/stop.png) and [action log](../artifacts/stability-r46/live/trigger3/actions.log) put him in the same move.
4. Both stopped games had action and move phase `0xE7`, a landing callback of `0x80650000` and a return address pointing into fighter data. R46 needed `0x8065167C`. R47 needed `0x8065171C`. The assembler expands the address load into two instructions. The old branch executed just the first instruction in its delay slot when the slide landed. [SubZeroSpecials.map_](../extra_characters/SubZero/SubZeroSpecials.asm) now loads the full address before choosing the collision routine. The fix changes 21 ROM bytes in that routine compared with R47. The symbol addresses match.
5. The [compiled replay](../scripts/stability_r46/slide_landing.py) uses fighter data preserved from both crashes. It supplies the terrain contact decision and runs the native landing dispatcher. The old builds reproduce the partial address. In [R48](../artifacts/landing-r48/candidate/landing.json), all four ports reach the normal transition on contact and remain airborne without contact. The checks include both recovery paths, a grounded slide and expired move ownership. Twenty controller input sequences on [R48 in Project64](../artifacts/landing-r48/live/s01.states) yielded 15 observed airborne slides and six direct returns to grounded idle in one match.

## Bomberman’s screen obstruction

The arena sometimes turned pink, red or peach with the timer, percentages and player markers still visible. The fight kept running underneath. It happened with one, two and four Bombermen. On Planet Zebes, substituting Bomberman for Sub-Zero in a Cú Chulainn, Skellington and Scorpion match reproduced it. Four Giant Dragonites did not show the same symptom.

Compare [R46](../artifacts/stability-r46/live/m08/0504.jpg) and [R47](../artifacts/billboards-r47/live/b04/0505.jpg) on Dream Land Beta 1. Both are 640 × 480 game views with 17 seconds left, the same four fighters and different port order. The game controls the camera zoom. See also the four-Bomberman match on Planet Zebes with 12 seconds left on [R46](../artifacts/stability-r46/live/m09/0551.jpg) and [R48](../artifacts/landing-r48/live/s09/0550.jpg).

R47 and R48 change how [Bomberman’s two gloves and helmet ball](../extra_characters/Bomberman/BombermanSprites.asm) face the camera. Each draw starts with the original local offset and uses the live joint to compute the world position and scale. The engine then draws a camera-facing sprite, replacing the partial projection matrix rewrite. Missing parts or an invalid scale skip that draw. This keeps the existing three objects and their lifetime checks. The matched tests support a rendering issue. They give no evidence of a crash caused by these sprites.

## Match log

Project64 3.0.1.5664 used GLideN64 c36ffa9, 8 MB RDRAM, [High item frequency](../artifacts/landing-r48/live/high.png) and [both item pages enabled](../artifacts/landing-r48/live/high2.png). Each ROM had a private, initially empty save directory. I used menu inputs, normal KOs, results screens and character select. No save states. Each timed series ran on one boot. I restarted R46 once for the additional four-stock reproduction.

- R46 rounds 1–12 and R47 rounds 1–7 had four level-3 CPUs. R47 rounds 8 and 9 had four level-9 CPUs.
- The two controlled reproductions used scripted jump and Down-B inputs on port 1 against three CPUs. They were R46 round 13 and R48 round 1. R48 round 2 onward had four level-9 CPUs.
- A recorded landing means the same fighter went from airborne action and phase `0xE7` to grounded idle `0x0A` in adjacent action samples within 460 ms. The count excludes slides which ended in midair, were interrupted or had unclear transitions.
- The screen check flagged saved frames with nearly uniform red or pink across the playfield. I checked flagged frames against normal transitions. Capture was sampled, with a longer gap during R46 round 3. Results and the next character select confirmed completion. Brief visual faults could escape sampling.

| Build | Round | Stage | Fighters in port order | Winner |
| --- | --- | --- | --- | --- |
| R46 | [1 · 1 min](../artifacts/stability-r46/live/m01/091.jpg) | Peach's Castle | Dragonite, Snake, Dr. Mundo, Bomberman | P2 Snake |
| R46 | [2 · 1 min](../artifacts/stability-r46/live/m02/result.png) | First Destination | Dragonite, Snake, Dr. Mundo, Bomberman | P1 Dragonite |
| R46 | [3 · 1 min](../artifacts/stability-r46/live/m03/result.png) | Dream Land | Dragonite, Snake, Sub-Zero, Kamek | P1 Dragonite |
| R46 | [4 · 1 min](../artifacts/stability-r46/live/m04/result.png) | Congo Jungle | Cú Chulainn, Skellington, Sub-Zero, Scorpion | P1 Cú Chulainn |
| R46 | [5 · 1 min](../artifacts/stability-r46/live/m05/result.png) | Planet Zebes | Cú Chulainn, Skellington, Sub-Zero, Scorpion | P3 Sub-Zero |
| R46 | [6 · 1 min](../artifacts/stability-r46/live/m06/result.png) | Planet Zebes | Cú Chulainn, Skellington, Bomberman, Scorpion | P3 Bomberman |
| R46 | [7 · 1 min](../artifacts/stability-r46/live/m07/result.png) | Planet Zebes | Cú Chulainn, Skellington, Bomberman, Bomberman | P1 Cú Chulainn |
| R46 | [8 · 1 min](../artifacts/stability-r46/live/m08/result.png) | Dream Land Beta 1 | Cú Chulainn, Skellington, Bomberman, Bomberman | P1 Cú Chulainn |
| R46 | [9 · 1 min](../artifacts/stability-r46/live/m09/result.png) | Planet Zebes | 4 × Bomberman | P1 Bomberman |
| R46 | [10 · 1 min](../artifacts/stability-r46/live/m10/result.png) | Hyrule Castle | 4 × Dragonite | P4 Dragonite |
| R46 | [11 · 1 min](../artifacts/stability-r46/live/m11/result.png) | Mad Monster Mansion | 4 × Dragonite | P4 Dragonite |
| R46 | [12 · 1 min](../artifacts/stability-r46/live/m12/result.png) | Kitchen Island | Gengar, Achilles, Dragonite, Dr. Mundo | P3 Dragonite |
| R46 | [13 · Stock](../artifacts/stability-r46/live/trigger3/fatal.png) | Meta Crystal | Sub-Zero, Mewtwo, Banjo & Kazooie, Marina | Crash |
| R47 | [1 · 1 min](../artifacts/billboards-r47/live/b01/result.png) | Planet Zebes | 4 × Bomberman | P1 Bomberman |
| R47 | [2 · 1 min](../artifacts/billboards-r47/live/b02/result.png) | Planet Zebes | 4 × Bomberman | P3 Bomberman |
| R47 | [3 · 1 min](../artifacts/billboards-r47/live/b03/result.png) | Planet Zebes | Bomberman, Skellington, Bomberman, Cú Chulainn | P3 Bomberman |
| R47 | [4 · 1 min](../artifacts/billboards-r47/live/b04/result.png) | Dream Land Beta 1 | Bomberman, Skellington, Bomberman, Cú Chulainn | P3 Bomberman |
| R47 | [5 · 1 min](../artifacts/billboards-r47/live/b05/result.png) | Planet Zebes | Bomberman, Skellington, Scorpion, Cú Chulainn | P1 Bomberman |
| R47 | [6 · 1 min](../artifacts/billboards-r47/live/b06/result.png) | Peach's Castle | Bomberman, Dr. Mundo, Snake, Dragonite | P4 Dragonite |
| R47 | [7 · 1 min](../artifacts/billboards-r47/live/b07/result.png) | First Destination | Bomberman, Dr. Mundo, Snake, Dragonite | P4 Dragonite |
| R47 | [8 · 8 min](../artifacts/billboards-r47/live/b08/result.png) | Dream Land | Bomberman, Dr. Mundo, Snake, Dragonite | P4 Dragonite |
| R47 | [9 · 3 min](../artifacts/billboards-r47/live/b09/error.png) | Meta Crystal | Bomberman, Gengar, Sub-Zero, Kamek | Crash |
| R48 | [1 · 1 min](../artifacts/landing-r48/live/s01/result.png) | Meta Crystal | Sub-Zero, Fox, Dedede, Ness | P3 Dedede |
| R48 | [2 · 3 min](../artifacts/landing-r48/live/s02/result.png) | Meta Crystal | Bomberman, Gengar, Sub-Zero, Kamek | P2 Gengar |
| R48 | [3 · 3 min](../artifacts/landing-r48/live/s03/result.png) | Planet Zebes | Bomberman, Gengar, Sub-Zero, Kamek | P1 Bomberman |
| R48 | [4 · 3 min](../artifacts/landing-r48/live/s04/result.png) | Meta Crystal | 4 × Sub-Zero | P3 Sub-Zero |
| R48 | [5 · 3 min](../artifacts/landing-r48/live/s05/result.png) | Hyrule Castle | Sub-Zero, Bomberman, Scorpion, Dragonite | P4 Dragonite |
| R48 | [6 · 1 min](../artifacts/landing-r48/live/s06/result.png) | Mad Monster Mansion | Sub-Zero, Bomberman, Scorpion, Dragonite | P4 Dragonite |
| R48 | [7 · 1 min](../artifacts/landing-r48/live/s07/result.png) | Mute City | Sub-Zero, Bomberman, Scorpion, Dragonite | P4 Dragonite |
| R48 | [8 · 1 min](../artifacts/landing-r48/live/s08/result.png) | Kitchen Island | Sub-Zero, Bomberman, Bomberman, Bomberman | P3 Bomberman |
| R48 | [9 · 1 min](../artifacts/landing-r48/live/s09/result.png) | Planet Zebes | 4 × Bomberman | P3 Bomberman |
| R48 | [10 · 1 min](../artifacts/landing-r48/live/s10/result.png) | Dream Land Beta 1 | 4 × Bomberman | P3 Bomberman |

## Build and limits

The [builder](../scripts/stability_r46/project64.py) keeps the R46 inputs, including the N56 Sub-Zero package. It replaces Bomberman’s sprite assembly and only the map callback in that Sub-Zero package. [Pressure checks](../artifacts/landing-r48/pressure.json), [12 sprite tests](../artifacts/landing-r48/candidate/sprites.json), [81 roster regressions](../artifacts/landing-r48/candidate/regressions.log) and the other checks in the receipt used the R48 image.

The assembler and test commands use the locked environment and shared lease. For example, this reruns the captured landing checks locally.

```powershell
$py = '.venv/Scripts/python.exe'
& $py -B scripts/heavy_resource.py --task 'R48 landing' -- $py -B scripts/stability_r46/project64.py R48 landing
```

The replay needs the retained R46, R47 and R48 candidates and the two captured game memory images. Live evidence is local under `artifacts`. The emulator checks used copies of the installed program and configuration with matching ROM profiles. The original emulator session and the player’s saves stayed separate.

**After a cold boot**, set VS Options → Item Switch → Appearance % to High again. R48 [still had High at the end of the series](../artifacts/landing-r48/live/end-high.png). R46 and R48 returned to [four stocks](../artifacts/landing-r48/live/restart-rules.png) and [items off](../artifacts/landing-r48/live/restart-items.png) on restart. [Settings.asm](../src/Settings.asm) loads these tournament defaults at boot. The private Project64 saves occupied 32 KiB each. This test did not verify persistent data in the upper banks of the SRAM96 layout.

**Untested** · Physical N64, actual multiplayer controllers, other plugins, other game modes and longer play sessions. The 88.4 MiB image exceeds the builder’s 64 MiB console warning. EverDrive-64 PRO settings would be SRAM96 and Start Game / STD.

R48 SHA-256 `082b593e38c1e7ef7efb7295605eff323056233abe7549d223f493f40e866c91`
