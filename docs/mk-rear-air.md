# Back Air, Down Air and landings · N52

[Two-fighter ROM](../artifacts/n52/MK-REAR-AIR-20261219-SRAM32.z64) · [Full speed](../artifacts/n52/view/attacks.gif) · [N51 and N52 viewer](../artifacts/n52/view/index.html) · [Silhouettes](../artifacts/n52/view/silhouette.png)

Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** with a save separate from R42. This pair continues [N51](mk-tilts.md). The full-roster pick stays on R42.

## Try these with a second player

1. Jump past the other fighter and kick back across their shoulder. Repeat just above the floor. Does the heel connect where it appears to hit?
2. Drop the hammer fist onto a standing opponent, then a shield. Check the reach under the knees and try it offstage. The new glove has a smaller hitbox than the old boot.
3. Miss both moves on purpose. Touch down during the strike, as the limb retracts and after the whole move. Try Z-cancelling the same strikes. Swap sides and fighters. Watch for a sudden change of pose, especially at the start of Down Air or at full extension on Back Air.

## Motion review

Both moves use each fighter’s saved rig, original jump physics and existing timing. Scorpion folds farther into his kick. Sub-Zero holds the chest higher and reaches farther back. The mask turns toward the target while the hips carry the rear heel through the arc. The lead foot catches the landing as the rear knee folds. For the hammer fist, the free arm swings back, the knees clear the striking hand and the glove stays low through touchdown before the fighter rises back into guard.

| Move | Active ticks | Normal damage, Scorpion / Sub-Zero | Launch | Dedicated landing ticks, Scorpion / Sub-Zero |
| --- | --- | --- | --- | --- |
| Back Air | 7–12 | 11% / 12% | 35° | 14 / 15 |
| Down Air | 10–16 | 11% / 12% | 270° | 18 / 18 |

Ticks start at zero. The rear boot now carries Back Air. The right glove carries Down Air. The other three aerials, jump, fall and common landing clips, ground attacks and all other fighter animations retain N51’s bytes.

Compare [Scorpion](../artifacts/n52/view/Scorpion-compare.png) and [Sub-Zero](../artifacts/n52/view/SubZero-compare.png) at matching scale. The viewer shows four examples per move, including **Late fist** and **Late heel** on the last tick before autocancel. Contact points mark the centers of active hits. The camera follows the fighter in place, without stage travel or hitstop. The GIF samples every other tick at normal speed.

### Landing transitions

The game switches directly to the first landing pose at normal speed. The custom landing applies on Back Air ticks 4–27 for Scorpion and 4–26 for Sub-Zero, and on Down Air ticks 6–31 and 5–31 respectively. Autocancels and successful Z-cancels bypass it. The common route can go straight to idle or to an ordinary landing, depending on descent speed.

For every tick in each dedicated landing window, the [pose report](../artifacts/n52/view/review.json) measures the distance from each of 25 joint centers to the first landing pose in model space. Lower values mean less change of pose at touchdown. The averages exclude stage motion and do not measure play feel.

| Mean distance per joint | Scorpion N51 | Scorpion N52 | Sub-Zero N51 | Sub-Zero N52 |
| --- | ---: | ---: | ---: | ---: |
| Back Air | 74.2 | 49.0 | 114.7 | 58.4 |
| Down Air | 49.3 | 47.9 | 72.1 | 53.4 |

The heel retracts much more naturally on an ordinary landing. The hammer follows through into a low crouch. A single first pose still leaves some abrupt changes on extreme timings. The largest single-joint jump on Down Air increased from about 196 units to 219 for Scorpion and 299 for Sub-Zero, mainly when interrupting the initial swing. Across all four landing clips, the lowest boot stays within 0.7 scaled units of the floor and the glove clears it. Each landing finishes within six model units of the corresponding guard on every joint. The attacks end within three units of the first fall pose. See the [Scorpion transitions](../artifacts/n52/view/Scorpion-joins.png) and [Sub-Zero transitions](../artifacts/n52/view/SubZero-joins.png).

## Verification

Both saved scenes reproduced the eight changed clips. The [compiled command tests](../artifacts/n52/Pair/commands.json) cover all five aerials, both directions, three sizes, 372 active hitbox samples and 200 landing cases, including Z-cancel boundaries. The [jump interruption checks](../artifacts/n52/Pair/interrupts.json) switch from backward double jump at tick 10 into each aerial in both directions. They verify the jump pivot releases and all 25 body joints load. These checks select actions directly and simulate floor contact. Jab loops, smashes and allocation across all 99 fighter slots were also checked.

See all five landing sequences for [Scorpion](../artifacts/n52/view/Scorpion-landings.png) and [Sub-Zero](../artifacts/n52/view/SubZero-landings.png). The detailed visual review covered the two revised attacks and their landings. Among the unchanged attacks, Forward Air and Up Air still have a sharp cut if the boot is fully extended at touchdown. Other moves and presentation were outside this pass. Live input routing, opponent reactions, stage contact, hitstop and match pacing still need Project64 or hardware playtesting.

Continue from `codex/mk-rear-air` or `artifacts/n52/workspace`. ROM SHA-256 `7fbad16b1e47093397482d45d73ce9f35d3fb6a4cb8230f1dfa41aaa8bfbab6a`.
