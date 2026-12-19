# R28 · Scorpion’s spear, flame and teleport

December 17, 2026 · [Play R28](../Playtest/EXTRA29-20261217R28-SCORPION-SRAM96.z64) · [Compare all six moves](../artifacts/s28/review/final1/index.html) · [Original repair plan](scorpion-b-moves-plan.md)

Pick **Scorpion 0x64** in the full roster. R28 keeps the R27 save layout, Cú Chulainn’s presentation and both R26 ninja models. On EverDrive-64 PRO select **SRAM96** and **Start Game / STD**.

## Try this on Dream Land

1. Put a second player on **Kirby** at 0%, standing on the same floor about one fighter height away. Tap **B**. Look for one “Get over here!”, one 5% hit, a taut rope and a stop in front of Scorpion. Switch sides. Try a shield and a miss, then jump and cast again. Check that he can throw a second spear after getting hit.
2. Step close and hold still for **Down B**. Watch Scorpion reach for his mask, lean in and breathe fire down across Kirby. Try shielding partway through and landing during an air breath. Check for stray fire after an interruption.
3. Aim **Up B** diagonally toward a ledge. Watch for the smoke, the exit flash and the fist. Try a wall, a missed ledge and a backward exit. Check that he becomes visible and controllable again. Check the mask, shins and boots after landing and respawning.

## What changed

| Move | Change | Timing and damage |
| --- | --- | --- |
| Neutral B · Spear | He plants his feet, turns into a low cast, braces and yanks back. The silver barbed kunai has a brass collar and a thicker gold rope. His throwing hand was too high for standing Kirby. It now releases at 242 units above the origin, down from 513. Air aim stays high. | Frame 12, 5 damage. Same range, hit radius and voice clip. |
| Down B · Flame Breath | The mask gesture leads into three overlapping tongues of red and gold fire. The mouth dips and the puffs descend, more steeply on the ground. | Frames 12, 18 and 24, 3 damage per connecting puff. |
| Up B · Teleport Punch | He crosses his guard, disappears in smoke and comes back with the knee up and right fist drawn back. A spark marks the exit. The extended punch follows through into recovery. | Vanish at 12, return at 24, punch active on 28–31 for 8 damage. |

## What the checks show

The same two idle poses of Kirby and Mario were sampled facing both ways. [R27](../artifacts/s28/contact/r27.json) and [R28](../artifacts/s28/contact/r28.json) used matching starts and each fighter’s own vulnerable areas.

| Grounded contact | R27 | R28 |
| --- | ---: | ---: |
| Spear against standing Kirby at 180, 300, 600 and 1,400 units | 0/16 | 16/16 |
| Same casts against Mario | 16/16 | 16/16 |
| Individual flame pulses against both at 180, 300 and 420 units | 0/72 | 72/72 |
| Unwanted hits at 2,300 for spear or 800 for flame | 0/32 | 0/32 |

[Native damage checks](../artifacts/s28/contact/r28.native.json) confirmed one 5% hit and six frames of hitlag in all 16 midrange and long spear trials. [Pull traces](../artifacts/s28/contact/r28.travel.json) followed the actual position writes. The gap closed from 600 to about 134 units and from 1,400 to about 187. Separate flame trials queued 3 damage each. A complete breath still needs a match to establish how many pulses connect.

These checks step the game routines with a fixed attacker and neutral inputs. They stop before stage collision and omit match scheduling, full reactions, jostling and ledges. [Spear callbacks](../artifacts/s28/contact/r28.callbacks.json) cover interruption and cleanup. [Build checks](../artifacts/s28/candidate/qualification.json) include 81 full-roster regressions, 19 special checks on each build and an exact repeat of the six animations, two prop files and two move tables. Only the six animation entries changed in the ROM file table. Move logic, effects and props also changed in resident code and data.

## Motion review

[Game speed](../artifacts/s28/review/final1/Comparison.gif) · [Slow](../artifacts/s28/review/final1/Slow.gif) · [Ground poses](../artifacts/s28/review/final1/ground-reverse.png) · [Air poses](../artifacts/s28/review/final1/air-reverse.png)

R27 and R28 were compared at the same scale over 296 paired frames, covering the ground and air versions of all three specials through recovery. The spear now has a clear pull after the release. The head dip links the three bursts, and the raised knee separates the teleport windup from the punch. The near shoulder still covers part of the mask from one side. The viewer decodes exported poses and approximates prop paths. Travel, actual hits, sound and live effects need a match. Selection, normal attacks, movement and respawn were outside this motion pass.

Project64 and N64 results remain open. Source checkpoint `codex/scorpion-r28` is based on `codex/cu-chulainn-r27`. ROM SHA-256 `0953a1352d36ecc65e2f13870da0c64b3fc01d8bf54238300564fd4fed0b49e5`.
