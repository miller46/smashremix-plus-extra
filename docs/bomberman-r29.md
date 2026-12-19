# R29 · Bomberman’s reach and stock icon

December 17, 2026 · [Full roster](../Playtest/EXTRA29-20261217R29-BOMBERMAN-SRAM96.z64) · [Compare R28 and R29](../artifacts/b29/comparison/index.html) · [Original plan](bomberman-contact-plan.md)

Pick **Bomberman 0x4F**. On EverDrive-64 PRO, use **SRAM96** and **Start Game / STD**. R29 carries forward the rest of [R28](scorpion-r28.md), including its save layout.

### One match on Dream Land

Have player two pick Kirby and stand in the center. Start right next to Kirby, run and press A, then try again from a step away. Short-hop toward him with a forward punch, then turn around and try a falling back kick. Try a grab against shield and a throw in each direction. Change sides, lose a stock and look for the pink antenna next to the remaining lives.

**The grab is deliberately generous.** It can reach well beyond the gloves. Watch for a jarring pull at maximum distance, particularly against a large fighter. If DK crouches right behind Bomberman, the grab should miss.

### What changed

All 15 A attacks and grab now use two or three overlapping spheres. Running A starts on tick 6, four ticks earlier. Forward air, back air and grab each start one tick earlier and stay active longer. Neutral air covers both boots and the middle of the scissor kick. Forward tilt stays active for two more ticks. Down smash keeps its two distinct sweeps. Damage, knockback, recovery, landing timing, vulnerable areas, throw releases and bomb behavior stay the same.

| Move | R28 → R29 active ticks | R28 → R29 radii | Extra reach on standing Kirby | Extra reach on standing Mario |
| --- | --- | --- | ---: | ---: |
| Running A | 10–13 → 6–15 | 40 → 140 + 120 | 120 | 120 |
| Forward air | 12–16 → 11–18 | 35 → 165 + 120 | 150–155 | 160 |
| Back air | 10–14 → 9–16 | 35 → 165 + 120 | 160–165 | 165–180 |
| Grab | 8–10 → 7–11 | 65 → 145 + 105 | 220–225 | 235 |
| Jab 1 | 5–8 | 76 → 115 + 90 | 40 | 40–50 |
| Jab 2 | 7–10 | 76 → 105 + 90 | 30–35 | 35 |
| Jab 3 | 9–13 | 80 → 135 + 100 | 55–60 | 60 |
| Forward tilt | 8–11 → 8–13 | 65 → 135 + 105 | 75 | 70–75 |
| Up tilt | 9–16 | 72 → 125 + 95 | 50–55 | 55 |
| Down tilt | 8–13 | 58 → 165 + 110 | 120–145 | 120 |
| Forward smash | 14–18 | 65 → 130 + 140 | 70–75 | Close miss → 480–500 total |
| Up smash | 13–19 | 96 → 125 + 95 | 30–35 | 30–35 |
| Down smash, front | 14–18 | 64 → 125 + 100 | 70 | 65–70 |
| Down smash, back | 23–27 | 64 → 125 + 100 | 60–70 | 60–65 |
| Neutral air | 9–28 | 56 → 130 + 120 + 105 | 85 | 85 |
| Up air | 10–21 | 74 → 115 + 90 | 45–50 | 40 |
| Down air | 13–28 | 65 → 190 + 190 | Close miss → 155 total | Close miss → 130–135 total |

Three attacks needed more coverage than planned. A second sphere at the shoulder keeps forward smash from stepping past another Bomberman. The wider down tilt and down air reach standing DK. All three connected from touching distance on the first active tick facing either way.

Reach is the continuous gap covered from touching distance up to the first miss, sampled every five stage units. Ranges reflect two opposing poses. Where R28 missed at touching distance, the table gives R29’s total reach. The aerial figures compare level positions. The spacing test includes the forward travel of the slide. It omits stage and player push interactions.

[Main four moves](../artifacts/b29/comparison/Contact.png) · [Other attacks](../artifacts/b29/comparison/Others.png) · [All radii and offsets](../scripts/bomberman/bm64_contact.py)

The old life counter shrank a portrait into 80 pixels. The new [8×10 design](../artifacts/b29/comparison/Stock.png) uses a white helmet, peach window, two black eyes and a bright pink ball. Curved eyes merged at this size. All five palettes match the new design after decoding the ROM. The larger HUD emblem and selection portraits are unchanged.

### Offline evidence

- [Spacing sweep](../artifacts/b29/r29/contact.json) covered 864 situations against Kirby, Mario, DK and Bomberman, including crouches, both facings, rising and falling paths and both sweeps. Across 139,104 sampled starting gaps, every previously successful contact still connected. All 544 level comparisons connected at touching distance without gaps through the last hit. The moving aerial paths use controlled height and drift.
- [R28 native checks](../artifacts/b29/r29/R28-native.json) and [R29 native checks](../artifacts/b29/r29/R29-native.json) ran the game’s attack creation and collision routines with fresh fighters and supplied pose matrices. At a 150-unit gap, forward and back air went from 0/8 to 8/8 hits at their matched contact ticks against standing Kirby and Mario. All 114 overlapping attack samples queued one damage event across two consecutive searches. The 800-unit controls missed.
- The first R29 grab could catch a crouching opponent behind Bomberman. Moving both spheres forward with the step gave 0/80 catches from behind and 80/80 catches at a 75-unit gap in front. [DK’s rear head check](../artifacts/b29/r29/rear.json) covered all 161 crouch poses against both spheres on all five active ticks.
- [Two-fighter throw test](../artifacts/b29/r29/paired-throws/summary.json) followed the actual capture, hold, throw, release and separation against DK. He stayed in front during the hold. Forward throw released on tick 14 for 7 damage, back throw on tick 17 for 8.
- [Interrupted long grab](../artifacts/b29/r29/interrupted-425/summary.json) started with the fighters’ origins 425 units apart. DK settled into the same forward hold as the close catch. Interrupting the hold cleared both links for all eight subsequent updates. The game moved his origin inward by about 256 units on capture. The visible body follows a different point on the model, so check how abrupt the pull looks in a match.
- [Grab against shield](../artifacts/b29/r29/shield-walk-325/summary.json) started with a 325-unit separation and one slow walking input. Player two held Z. DK entered the full shield state before the grab, transitioned into capture, then detached cleanly on interruption. This tests one shielded opponent. The two-player routines run offline without a display.
- [Export](../artifacts/bomberman/r29-export2/export.json) reopened 118 actions and reproduced 41 clips. All 199 animation files match R28. After the scoped build, the full roster was reassembled with the revised grab, low sweep, forward smash and down air. [Qualification](../artifacts/b29/r29/qualification.json) covers the final ROM, 22 package tests, boot, memory sizing for 126 fighters, 23 bomb callback checks and 81 roster tests.

### Review and remaining checks

The fixed-scale side views show broader coverage on the slide and the extended aerial limbs. The grab reaches furthest past the visible hand. The [viewer](../artifacts/b29/comparison/index.html) plays the four priority actions at normal speed, slowed and at contact. Drag the slider to inspect any tick. Other attacks have sampled poses. No animation was changed. This pass does not assess all transitions or unrelated actions.

The offline tests do not establish match feel, full combo behavior, normal attacks against shield, the longest capture transition, KO and respawn presentation or hardware performance. Jack’s Project64 and N64 results are pending.

Source checkpoint on `codex/bomberman-r29`. The [builder](../scripts/build_bomberman_r29.py) uses the matched R28 roster and the [fighter package](../extra_characters/Bomberman/). Run the [spacing checks](../scripts/bomberman/runtime/contact_r29.py) and [native checks](../scripts/bomberman/runtime/contact_native_r29.py) through the shared lease. The tested workspace is in `artifacts/b29/workspace`. Use `artifacts/b29/r29` for final receipts.

ROM SHA-256 `7450ae8adb6130821cd13ca87821fa4802d200b50471f2cfadf3e961907a8693`.
