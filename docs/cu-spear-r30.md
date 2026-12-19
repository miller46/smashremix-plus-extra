# Cú Chulainn · Spear jabs and charged launch · R30

[Play R30](../Playtest/EXTRA29-20261218R30-CU-SPEAR-SRAM96.z64) · [Timing and frame controls](../artifacts/cu-r30/review/index.html) · [Slow motion](../artifacts/cu-r30/review/R30-Slow.gif) · [R29 and R30 contact](../artifacts/cu-r30/review/R30-Comparison.png)

Choose **Cú Chulainn 0x54**. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**. Keep a separate R30 save. The layout tag changed from R29’s `b91e9369c5d41a13` to `31ca2484cb54a223`. R29 Bomberman carries forward.

## Try one stock on Dream Land

1. Have Mario stand on the center mark at **75% before impact**, stick neutral, with normal knockback. Stand far enough away that the point reaches him. Hold B until the spark, then release. A fresh spearhead hit takes him to **91%**. If he goes to 83%, that was the shaft. Take a step back for the next try.
2. Tap A once at arm’s length, then tap twice. Keep tapping with the stick centered. Cú alternates low and level stabs. Stop and shield. Compare holding A with tapping it quickly and try the sequence against Kirby. Check whether the defender can escape.
3. Try tap B and a full charge from a short hop. Check close hits, the tip and a clean miss beyond the blade. Have the other player punish the missed charge.

## What changed

| Input | Contact | Fresh damage |
| --- | --- | --- |
| Standing A | Short spear jab from guard, active on frames 3–5 | 3% |
| Second A | Higher thrust, active on frames 3–5 of the second jab | 4% |
| Rapid A | Alternating low and level stabs, active on frames 2–3 of each five-frame beat | 1% each |
| Tap B | Six-frame windup, then release frames 4–6 | 7% shaft or 12% point |
| Charged B | Spark at hold frame 30, then release frames 6–10 | 8% shaft or 16% point |

A starts and ends with planted boots. Both jabs open the next input on frame 8. The game counts A presses and releases toward the flurry, so a quick third press can start it. A held button alone never starts it. Each new press or release during a stab can request one more. Without a new input, the current stab finishes and Cú recovers for eight frames. Directional shield attacks and aerial A remain available.

The B animation, spark, timing, damage and 35° angle stay the same. Ground and air share the new knockback. On a tap the base rises from 35 to 40, with growth rising from 62 to 72 on the shaft and 80 to 90 at the point. At full charge the base rises from 40 to 58, with growth rising from 74 to 100 on the shaft and 92 to 104 at the point. An early test found only shaft contact on a standing Kirby pose. I widened the tip radius from 60 to 105 units on tap B and from 71 to 110 at full charge. This leaves the center on the same blade. In the sampled standing poses, the charged point reaches Kirby from gaps of 475 to 830 units and Mario from 475 to 825.

## Evidence and limits

**Launch.** [Compiled launch comparison](../artifacts/cu-r30/final/launch.json) projects when an unsteered opponent crosses Dream Land’s side boundary before regaining control. At 75% the fresh charged tip sends Mario 6,206 horizontal units in R29 and 9,091 in R30 over the duration of hitstun. The side boundary is at 9,000. R30 reaches it on frame 100 of 104. At 74%, travel through hitstun is 8,965. The projected threshold moves from 104% to 75% on Mario, 85% to 60% on Kirby and 128% to 93% on DK. The close charged hit at 75% moves him 4,240 units, up from 2,177. These estimates use the compiled knockback, launch, gravity and decay routines with supplied contact, flat ground and no terrain, wind, steering or recovery. A live KO can differ.

**Reach.** The [spacing sweep](../artifacts/cu-r30/final/spacing.json) samples both directions in five-unit gaps from touching against standing and crouching Kirby, Mario and DK. At the first standing pose, the first jab’s continuous reach rose from 250 to 635 on Mario and 220 to 680 on Kirby. The [follow-up estimate](../artifacts/cu-r30/final/reach.json) moves the original upright hurtboxes through eight knockback updates. Against Mario at 75% the second jab still reaches through a 600-unit starting gap. The estimated starting gap for both jabs and the first two rapid stabs is 565 units or closer against the same Mario pose. A jab at maximum range can leave the follow-up short. This estimate resets the upright pose after each shove without extra momentum. Hitstop, moving bodies, reactions, shields, interruptions and stepping off an edge still need playtesting. With Mario starting the sequence at 75%, the model gives the first rapid stab seven frames of hitstun and the next stab begins five frames later. Check how easily a second player can move out of the sequence.

**Motion.** The [saved scene replay](../artifacts/cu-r30/replay.json) reproduced all five new clips. The [game-speed sequence](../artifacts/cu-r30/review/R30-Spear.gif) compares the two versions with tap B at a fixed scale. The spear drops straight into the jab and retracts before the next beat. On the shield side the hand is partly hidden, but the point and cape show the pulse. The lower strike is easiest to see in slow motion. Both beats meet in the same tucked pose. I reviewed the full five-action A sequence through the return to guard and compared tap B. The other 39 bound clips, inherited actions and off-axis transitions received no full artistic review here.

**Checks.** [Qualification](../artifacts/cu-r30/final/qualification.json) · [Two radius changes](../artifacts/cu-r30/final/delta.json) · [A inputs](../artifacts/cu-r30/candidate/chain.json) · [Ground contacts](../artifacts/cu-r30/candidate/combat.json) · [Neutral B contacts](../artifacts/cu-r30/final/contact.json). The first full build covered 18 jab input sequences, 562 ground attack cases and 250 aerial cases. In the final ROM all 39 other Cú clips and 2,723 named animations for the rest of the roster matched R29. The final assembly changed only the two spearhead radii. Launch, reach, 14 special checks, 184 Neutral B contact cases and roster qualification ran against that assembly. The unchanged A inputs, animation playback and aerial checks use the earlier full build. The assembly repeats R29’s three warnings about Kazuya and Meta Knight grab states. All tests ran offline with some game services simulated. Jack’s Project64 and N64 results remain open.

Source checkpoint on `codex/cu-chulainn-r30`, with the matched local package in `artifacts/cu-r30/workspace/extra_characters/CuChulainn`. On that branch the release recipes live in `scripts/cu_chulainn/r30`. Keep the mixed checkout’s experimental Cú package separate. Use the locked interpreter and one shared resource lease per job. In a separate replay checkout with the baseline artifacts, run `stage.py` from the release branch to combine the R29 roster and saved R30 package. Then run `build.py scoped candidate` and `verify.py`. To reauthor the five motions run `bake.py`, `package.py` and `replay.py` before assembly.

ROM SHA-256 `b67cbb84e145860e3f164cfa2cb4c40ac9fe0e4661249b06137ff604a4e5142d`
