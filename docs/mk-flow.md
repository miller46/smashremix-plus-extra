# Aerial landings, falling and Sub-Zero’s sprint · N53

[Two-fighter ROM](../artifacts/n53/MK-FLOW-20261219-SRAM32.z64) · [Full speed](../artifacts/n53/view/attacks.gif) · [Compare N52 and N53](../artifacts/n53/view/index.html)

Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** with a save separate from the R42 full roster.

## What to try

1. Start with Sub-Zero. Run for two strides, brake, reverse and drive into the knee. Swap fighters and try the same inputs.
2. Drop from a jump, a backward double jump and Up B. Check the arms, trailing boot and knees as the fighter reaches the floor. Try Up B close to a platform as well as from high above it.
3. Land while the Up Air boot is above the mask. Repeat as the leg comes down. Try the other four aerials just before impact, at full extension and late in recovery. Compare normal landings with Z-cancels and autocancels.

## What changed since [N52](mk-rear-air.md)

The shared attacks were in both slots. Sub-Zero still had his older high stride, an eight-tick ordinary fall that stopped and very little movement after Up B. His longer limbs also exaggerate a sudden change of pose. The [standing attacks](../artifacts/n53/view/standing.png) show the same punches, tilts and smashes on both frames. These are selected strike poses only.

- [Run](../artifacts/n53/view/run.png) · Sub-Zero lowers the knees, pumps his arms opposite the legs and carries that posture through the dash, pivot, brake and attacking knee. Scorpion keeps the sprint Jack liked. Both use 20 ticks per stride. Sub-Zero still runs slightly taller.
- [Descent](../artifacts/n53/view/fall.png) · The four jump starts open earlier. Each fighter extends one boot while the other leg and forearms follow. Falls after the first and second jumps loop over 36 ticks each. The deeper pitch after Up B loops over 40. Light, heavy and special landings settle into guard.
- [Scorpion](../artifacts/n53/view/Scorpion-compare.png) and [Sub-Zero](../artifacts/n53/view/SubZero-compare.png) · The punching arm draws back on Neutral Air. Forward Air folds the kicking leg. Back Air unwinds over the lead foot. Up Air brings the boot down through a bent knee. Down Air carries the fist into a low catch. Sub-Zero also has revised airborne attacks and both Up B animations fitted to his proportions.

The landing now depends on when the fighter touches down. After the engine chooses a dedicated aerial landing, the fighter takes five ticks to settle from the outgoing pose into the ordinary landing keys. The fitted boot soles guide the first foot to the floor. Similar poses share 34 transitions for Scorpion and 41 for Sub-Zero. A landing late in recovery no longer repeats the strike. Hit timing, damage, special travel, landing lag and cancel rules are unchanged. A successful Z-cancel or autocancel can still cut directly to idle or a common landing. Early floor contact during Up B uses its own route.

## Offline review

The [pose report](../artifacts/n53/view/review.json) compares the last attacking pose and first grounded pose at all 228 ticks that lead to a dedicated landing. Values are mean distances across 25 joint centers in model units, excluding stage motion. The viewer uses the packed clips and the transition tables verified against the ROM. Choose a timing to compare the same moment at matching scale.

| Aerial | Scorpion N52 | Scorpion N53 | Sub-Zero N52 | Sub-Zero N53 |
| --- | ---: | ---: | ---: | ---: |
| Neutral | 76.2 | 34.8 | 78.3 | 31.2 |
| Forward | 89.4 | 41.3 | 86.8 | 44.3 |
| Back | 49.0 | 21.7 | 58.4 | 20.8 |
| Up | 102.8 | 31.3 | 107.4 | 37.7 |
| Down | 47.9 | 27.2 | 53.4 | 30.5 |

Up Air shows the clearest improvement. Its largest single-joint jump on contact fell from 643 to 154 for Scorpion and 745 to 155 for Sub-Zero. The leg still moves quickly as it comes down. Check the turn on Back Air and the last part of the high kick at match speed.

Reopening the saved scenes reproduced the 42 changed clips. The [compiled checks](../artifacts/n53/Pair/commands.json) cover 372 active aerial samples in both directions at three sizes, 200 landing and airborne cases, 468 ground attack samples and the Z-cancel boundary. The [animation player](../artifacts/n53/Pair/playback.json) ran through all ten dedicated landings into the original player and through all six fall loop boundaries. The [interruption tests](../artifacts/n53/Pair/interrupts.json) switch from backward double jump into every aerial on both sides. Both allocation checks covered all 99 slots.

These are offline checks with selected actions and simulated contacts. The viewer follows the fighter in place without stage travel or hitstop. Controller routing, opponent reactions, platform contact and live pacing still need Project64 or hardware play. Other specials, reactions and presentation were outside the motion review.

Continue from `codex/mk-flow` or `artifacts/n53/workspace`. ROM SHA-256 `864caf9b5c730887b8a2d971091a66c1849d7609669f3a91737b145bd9149add`.
