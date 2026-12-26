# R53 · Recovery, attacks and stock icons

[Play R53](../Playtest/EXTRA35-20261226R53-RECOVERY-SRAM96.z64) · [Project64 profile](../artifacts/recovery-r53/candidate/Project64.rdb) · [Compare 30 clips](../artifacts/recovery-r53/review/index.html) · [Offline results](../artifacts/recovery-r53/candidate/qualification.json)

December 26. **Back up your SRAM96 save and cold boot with 8 MB RDRAM.** The 35 extras, bonus order and save layout carry forward from [R52](contact-r52.md). [Clippy](clippy-c01.md) has a separate build and save. This image is 88.5 MiB, above the builder’s 64 MiB console warning. Project64 and N64 play are still open.

SHA-256 `35d89bd40f7fdae8f21613bb6eea229ec2eef7c35946faa2baeda2d1a1f33dcd`

## What to try on Dream Land

Start close against Kirby with items off. Swap sides, repeat from one step back, then lose a stock and rematch. The numbers in parentheses are bonus slots.

| Fighter | Change | What to check |
| --- | --- | --- |
| Achilles (11) | After the shield jab and spear thrust, fresh A taps can repeat the thrust every eight animation ticks for 2–3% per hit. Up B gains height on all three angles. | [Tap A repeatedly](../artifacts/recovery-r53/review/index.html#Achilles-JAB_2), release, then try holding it. Check the last stab returns to guard. Try a steep recovery and a long one. |
| NFL Blitz (12) | Running A goes from 11% to **19%**. Base knockback rises from 25 to 42 and growth from 75 to 101, with a 38° launch. Up B gains height and forward speed. | Hit with the shoulder from a run. Check KO power at mid percent and whether a shielded charge is punishable. Down B stays the same. |
| Giant Gyarados (22) | Both jabs, tilts and smashes connect sooner and stay active longer. The wave travels down the body through seven jump and fall clips. | [Forward smash](../artifacts/recovery-r53/review/index.html#Gyarados-FSMASH) a landing Kirby, cover both sides with down smash, then watch the [tail unwind](../artifacts/recovery-r53/review/index.html#Gyarados-AIR_JUMP_F) during an air jump. |
| Kamek (23) | The actor scale falls from 1.05 to 0.92 in select and battle. The spell shapes and contact radius grow 40%. The [broom ride](../artifacts/recovery-r53/review/index.html#Kamek-USP_AIR) lasts 48 ticks, up from 40. | Compare the [select pose](../artifacts/recovery-r53/review/index.html#Kamek-MENU_SELECTED) with the match. Fire across a platform and test landing during the extra ride time. |
| Gengar (21) | [Smaller stock face](../artifacts/recovery-r53/review/hud-spell.png) with ears, eyes and a grin. The visible area is 12 × 10 pixels inside the regular 16 × 16 tile. | Check spacing with several stocks and a second costume. Lose one stock and check the row again. |
| Ludwig von Mises (29) | Up B starts with 21 forward and 96 upward speed, up from 14 and 83. | Try coming back from below the lip, then recover from outside the stage. |
| Scorpion (33) | [Both punches](../artifacts/recovery-r53/review/index.html#Scorpion-JAB_1) extend near shoulder height, with a separate lower hitbox for short fighters. Teleport speed increases from 96 to 116 for the same 12 travel ticks. | Jab Kirby standing and crouching. Aim Up B straight up when low. The 11 ticks before travel still cost height. |

## Recovery measurements

The [compiled recovery checks](../artifacts/recovery-r53/candidate/recovery-screen.json) start the fighter in midair with no sideways velocity. Each pair of numbers below gives forward travel and net height in game units, rounded at the end of the upward part of the special. The diagonal case starts at downward speed 30 and holds both stick axes at 55. The vertical case starts at rest with the stick straight up. All five retain their aerial jump and gain height in both tests.

| Fighter | R52 diagonal | R53 diagonal | R52 height from rest | R53 height from rest |
| --- | ---: | ---: | ---: | ---: |
| Achilles | 923, 615 | 1,160, 842 | 914 | 1,165 |
| Blitz | 703, 630 | 862, 974 | 810 | 1,154 |
| Kamek | 1,224, 1,428 | 1,385, 1,781 | 1,428 | 1,781 |
| Mises | 719, 721 | 885, 1,056 | 901 | 1,236 |
| Scorpion | 947, 262 | 1,116, 431 | 928 | 1,168 |

The probe runs the installed entry, update and physics routines on a controlled clock. It supplies movement flags where the animation normally sets them. It stops at descent or the start of helpless fall, so R52 Kamek can still coast beyond this measurement. It excludes stage collision, ledge capture, attack interruption and hit pause. These numbers describe motion under the specified inputs. Only a match can show which ledges are reachable.

## The rest of the custom roster

**Test Zangief and Rodman first with their last jump spent.** Zangief has the shortest diagonal recovery among the unmodified fighters with one air jump and directly comparable launch routines and relatively slow air drift. Rodman spends six ticks falling before he rises. **Also try Boris with a jump in reserve.** His jump and drift are both weak enough that he may struggle even before using Up B. No other fighter’s balance changed in this pass.

For a fair retest, leave Dream Land’s edge on the same side, spend the last jump, then press Up B as the fighter drops past the same landmark. Repeat with the jump saved. Record whether the fighter falls short horizontally, passes under the lip or rises past it without grabbing. Try both facings before changing a move.

| Fighter | Evidence and recommendation |
| --- | --- |
| Zangief | 559 forward, 658 up after a late diagonal. Air speed tops out at 26. Try a little more lift and distance first. |
| Rodman | 734 forward, 745 up. He loses 251 units during startup. Test reducing the early drop before increasing horizontal speed. |
| Boris | 655 forward, 819 up. His air jump starts at 79.9 against 3.6 gravity, with air speed capped at 25. Test a jump or drift adjustment if he still misses with a jump saved. |
| Bomberman | 838 forward, 788 up. The jet starts on tick 8 after a 274-unit drop. Check low starts. The long thrust already covers distance. |
| Skellington | 726 forward, 868 up. Check the tick 8 launch from a late fall and slow air drift before adding lift. |
| Dr. Mundo | 742 forward, 877 up. His startup reduces the fall substantially. Keep the present impulse for now. |
| Cú Chulainn and Sub-Zero | 1,133 and 1,096 up. Cú has less horizontal reach at 564. Try a wide return before considering any distance change. |
| Dragonite | Five air jumps and a large ledge window offset a final special that travels 453 forward and 745 up. Leave the special alone for now. |
| DK Ult | Spinning Kong covers roughly 2,416 forward and 899 up through tick 70. Preserve the long sideways route. Test a missed vertical grab separately. |
| Kazuya | 828 forward and 1,457 up with immediate lift. No clear need for a boost. |
| Knuckles, MKnuckles, CBKnuckles and CBMKnuckles | All four springs reached 1,655 up. They can also glide. Keep the launch as is. |
| Mr. Game & Watch, Plus and 3D | The three launches gain roughly 2,334, 2,418 and 1,882 vertically. Even the shortest has substantial lift. |
| Rebecca | The startup stalls the fall. The first five travel ticks alone give 911 forward and 819 up. Check aiming before adding power. The probe ends before braking. |
| Snake | With Cypher intact, the hang reaches 37.4 upward speed after gravity by tick 11. Try interruption and release timing. No evidence for more thrust. |
| Core, Stout and Tall | Same aerial dive, same 93.6 jump speed, same animation with 1,171 vertical and 627 forward span. Check size-dependent ledge grabs individually. |
| Cloud | The rising track spans 1,086 vertically and only 113 forward. Check a wide miss first. A sideways adjustment may be more useful than height. |
| Ken and Ryu | Both have a 1,308-unit rising track. Holding B selects a stronger Shoryuken. Compare tap and hold before increasing the weaker version. |
| Terry | The light and strong tracks span 1,110 and 1,332 vertically. Hold B through tick 6 to test the strong route. |
| Meta Knight | Five air jumps plus Shuttle Loop with a 2,233-unit vertical track. Keep current recovery. |
| Clippy (C01 only) | Two air jumps, 2.0 gravity, air speed 34 and a 1,573-unit rising track. No sign of a height shortage. |

The final six rows use the first joint’s animation range before special-specific multipliers. Those ranges are **not** travel distances. The jump probe runs the common aerial jump check for every extra. Gengar and Gyarados keep their five and two air jumps, respectively. The [full measurements](../artifacts/recovery-r53/candidate/recovery-screen.json) include those two and separate C01 from R53.

## Offline evidence

All 33 groups passed, including [81 regression tests](../artifacts/recovery-r53/candidate/regressions.log), boot, memory, action dispatch and the existing Gengar jab check. The [seven Ken and Ryu replays](../artifacts/recovery-r53/candidate/cpu.json) cover CPU command selection. The ROM and the reviewed packages are linked by the [release receipt](../artifacts/recovery-r53/candidate/qualification.json).

- In a [four-port Dream Land simulation](../artifacts/recovery-r53/candidate/taps.json), controller taps produced Achilles’s two opening hits, then three extra thrusts starting on updates 23, 35 and 47. Mario went from 0% through 3%, 8%, 10% and 12% to 14%. Achilles returned to idle on update 68 after taps stopped. Scorpion’s two punches took Kirby to 3% then 6%. Both attackers finished standing.
- The [compiled input and contact checks](../artifacts/recovery-r53/candidate/combat.json) tested both facings. Without hit pause, three extra thrusts started at 8, 16 and 24. Holding A produced no extras. One new press generated one extra. Scorpion kept all three short-target contact ticks for each punch.
- All 16 Gyarados jab, tilt and smash variants overlapped the standing Mario, Kirby and Jigglypuff samples earlier and for longer. Forward smash changed from ticks 17–22 to 12–21 and up smash from 13–18 to 10–18. Down smash changed from 15–19 and 31–36 to 11–18 and 27–35. Damage and radii stayed the same. These are authored ticks, before hit pause.
- In the [second Dream Land simulation](../artifacts/recovery-r53/candidate/charge.json), the dash attack hit Mario for 19% on update 7 and Gyarados’s forward smash hit Kirby for 20% on update 11. This check entered both attacks directly, with fresh targets. It stops at contact and leaves KO distance and the dash input for controller testing.

### Motion review

The [matched-scale viewer](../artifacts/recovery-r53/review/index.html) pairs R52 and R53 on the same clock. The frame review covers both Scorpion punches, the Achilles spear reset, Kamek’s select pose, idle and broom, and samples of Gyarados’s jumps, falls, tilts and smashes. All 30 comparisons can be stepped in the viewer. [Gengar’s stock tiles and Kamek’s spell geometry](../artifacts/recovery-r53/review/hud-spell.png) come from the compiled tiles and matched projectile data.

The punches read as forward jabs on extension, with a clean return to guard. The spear tip comes back level and the broom stays seated through the extra travel time. Gyarados’s tail sweeps out and folds back under him. The wave reads most clearly on the second jump and is subtler during helpless fall. These changes look ready for controller testing. The viewer omits live menu framing, stage collision, camera movement and hit pause. I did not check every angle at full speed or review the rest of each fighter’s animations, complete in-game transitions, or the live HUD.

## Rebuilding locally

The [R53 scripts](../scripts/recovery_r53) apply the seven fighter changes on the matched R52 packages, retaining the earlier CPU repair. They use the pinned R50 inputs, R51 and R52 overlays, local R52 sources and contact scan, C01 for the separate recovery check, and the existing CPU replay fixture. Use a fresh `artifacts/recovery-r53` directory. Keep the original qualification results for comparison.

```powershell
$python = '.venv/Scripts/python.exe'
foreach ($step in 'stage','build') {
    & $python -B scripts/heavy_resource.py --task "R53 $step" --timeout 7200 -- $python -B -u scripts/recovery_r53/build.py $step
    if ($LASTEXITCODE) { throw "R53 $step failed" }
}
& $python -B scripts/heavy_resource.py --task 'R53 tests' --timeout 7200 -- $python -B -u scripts/recovery_r53/passes.py quick combat cpu art match charge roster all
if ($LASTEXITCODE) { throw 'R53 checks failed' }
```

Review the comparison viewer and receipts before running `publish.py` under the same lease. It verifies the candidate, prior image, input delta, save layout and checksums before copying to a vacant Playtest filename.
