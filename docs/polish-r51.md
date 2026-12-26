# R51 · Fighter identity and motion

December 25, 2026 · [Full roster](../Playtest/EXTRA35-20261225R51-POLISH-SRAM96.z64) · [Offline results](../artifacts/polish-r51/candidate/qualification.json) · [Project64 profile](../artifacts/polish-r51/candidate/Project64.rdb)

R51 starts from the [integrated R50 inputs](unified-r50.md). All 35 extra fighters keep their IDs, bonus order and SRAM96 layout. Cold boot with 8 MB RDRAM. Keep the R50 image and a copy of the save for comparison. At 88.5 MiB this build exceeds the builder’s 64 MiB hardware warning.

**All 33 offline check groups passed** on the image in Playtest. These comprise 24 roster groups, five checks for the fighters integrated in R50 and four R51 groups. Project64 and N64 play are still pending.

SHA-256 `c9ef32a79efce6a32b0357d88b1b73e6bbcb5d612993d06eccc4a363e4b8df26`

## First match

1. Hover over **Boris (14)** on both ports. Pick him immediately, then back out and choose him again after several seconds. Look for both feet to stay put, the glasses adjustment to read clearly, and the hips and face to come to rest together. Switch to another fighter and check that their turntable still runs. [Compare the 52-tick selection clips](../artifacts/polish-r51/Boris.html) at the same camera angle. The viewer isolates the clip from the menu rotation.
2. Pick **Gengar (21)**. Tap A once at touching distance, then try from just outside his reach. Check the two contacts and listen for the ice crack on the left punch. The follow-up uses physical knockback. It does not freeze the opponent. Hold or repeat A to check the transition into the existing rapid attack.
3. Lose a stock, switch colors and rematch. Check the [stock face and five percentage emblems](../artifacts/polish-r51/hud/index.html) against a bright background and a dark one. Gengar has his purple face on all eight costumes. Look for Boris’s 007 sight, Sub-Zero’s snowflake, Skellington’s grin, Cú Chulainn’s spear and shield and Zangief’s belt.

## Second match

- **Bomberman (13)** can kick a placed bomb at 52 units per tick. Ground speed falls by 0.4% per tick while armed. Test one immediate kick and another near the end of the three-second fuse. An unarmed bomb with less than one second left gets one second on its first kick. A second kick keeps the remaining time. Try a wall, a platform edge and a direct hit.
- **Dr. Mundo (19)** has new head, shoulder and torso acting on 19 reactions. Check low, high and body hits, both knockdown directions, getting up, teching, raising and dropping shield, both rolls and straining against a grab. The animation changes keep the original timing and anchors. The game still controls capture and release.
- **Stout (36)** opens the rear elbow on [back-air landing](../artifacts/polish-r51/Stout-LANDING_BAIR.png) and moves his free arm out on [back throw](../artifacts/polish-r51/Stout-THROW_B.png). The grabbing wrist retains its path. Compare [Core](../artifacts/polish-r51/Core-THROW_B.png) and [Tall](../artifacts/polish-r51/Tall-THROW_B.png).

## Recovery and scale

- **Dragonite (20)** against Kirby or Pikachu. Run into and away from his breath. Jump off both edges, turn around, recover low and climb back up. Test the camera at opposite ends of a stage and with both fighters close to a ledge.
- **Kamek (23)** against a second Kamek. Interrupt the broom before launch, during flight and just before helpless fall. Grab a ledge, take a hit while casting and start another spell. Watch each player’s prop separately.

## Achilles

The Greek announcer remains in place. All 16 fighter takes are missing. The [performance notes](achilles-voice.md) and [cue report](../artifacts/polish-r51/candidate/achilles-cues.json) cover Greek speech, effort, damage and the victory roar. The R51 installer checks supplied 16 kHz mono WAV files in `artifacts/achilles/redesign/voice/final` against the integrated move scripts. It leaves a missing role silent.

## What the offline checks cover

The [menu, HUD, bomb and ledge checks](../artifacts/polish-r51/candidate/polish.json) exercised 128 menu cases. A bomb kicked with 14 ticks left received 60. Kicking it again 30 ticks later left 30. Both directions traveled 1,467 units in the first 30 ticks on the test surface. Kamek and Dragonite ran the compiled recovery callbacks in both directions with simulated floor and ledge contacts. Stage geometry, camera framing on screen and controller timing still need a live match.

The [Hyrule comparison](../artifacts/polish-r51/candidate/castle.json) uses R37 from the local archive. Cú Chulainn’s percentage emblem lives inside the actor file. The check rebuilds both versions from the same source and checks the entire actor against each version. The castle, background, masonry, spear and Bomberman actor still match R37 byte for byte.

| Fighter | Findings |
| --- | --- |
| Boris | The previous clip had almost no yaw. The menu’s separate turntable could still carry it around the screen. The new preview holds the external yaw at zero for Boris only. In the [front and side comparison](../artifacts/polish-r51/Boris-SELECTED.png), the small turn reads through the shoulders and chin. The top of the fist still clears the glasses. In 209 quarter-tick samples, head and hip yaw differed by at most 0.22 degrees. |
| Gengar | The November 26 alternating proposal supplies the arm motion. The [right and left punches](../artifacts/polish-r51/Gengar.png) use a dip and shoulder turn to bring the contacts closer to the center line. The left fist is harder to see from behind. [A four-player Dream Land scene](../artifacts/polish-r51/candidate/scene-pair.json) ran two Gengars against Mario and Kirby. Both targets went from 0 to 3 to 8 percent, and both attackers returned to idle by simulation tick 27. Hit pause adds time to the authored frame numbers. Escaping between hits and holding A still need testing. |
| Mundo | [Knockdown](../artifacts/polish-r51/Mundo-2.png), [get-up and rolls](../artifacts/polish-r51/Mundo-3.png), [guard and grab](../artifacts/polish-r51/Mundo-4.png). The cleaver drops lower on the rise and the guard has a shorter chin tuck. The captured recoil is subtle in the three-tick pull. The new acting is confined to rotations. The forced release and grab escape rules are unchanged. The comparison omits stage movement and the opponent. |
| Stout | The elbow moves up to 60 model units farther out on landing and 32 in the throw. The logo stays visible under the rear sleeve. Both joining poses match the originals. Core and Tall retain their narrower sleeves and shared clips. |
| Dragonite | [Camera and collision probes](../artifacts/polish-r51/candidate/recovery.json) check four ports at three size settings. The ground attacks intersected all 324 paths with running poses of Kirby, Pikachu and Jigglypuff. The test uses straight-line speeds of 14, 32 and 48 units per tick. It checks overlap without resolving knockback or terrain. |
| Kamek | The same report covers 64 changes to hurt and ledge states across neutral, down and up specials. Stale callbacks left the incoming velocities and status alone, with no broom or sigil left displayed. |

## Rebuild

Run each step under the shared resource lease in a fresh `artifacts/polish-r51` folder. The stage step uses the pinned R50 Git inputs and local USA cartridge. The export is a reproducible overlay on that matched set. The shared checkout’s active fighter packages stay intact.

```powershell
$python = '.venv/Scripts/python.exe'
foreach ($step in 'stage','build','review') {
    & $python -B scripts/heavy_resource.py --task "R51 $step" --timeout 7200 -- $python -B -u scripts/polish_r51/run.py $step
    if ($LASTEXITCODE -ne 0) { throw "$step failed" }
}
```

The comparison suite additionally uses historical local test fixtures. Run `scripts/polish_r51/run.py suite` under the same lease. Each check runs in a fresh interpreter. A receipt applies only to the exact ROM hash. The review sheets and native callback probes are offline evidence. Jack’s emulator and console results remain open.
