# Dennis Rodman • Phase 2

**P5 · December 25** · [Play P5](../artifacts/rodman/foundation/P5/RODMAN-P5-SRAM32.z64) · [Compare with P3](../artifacts/rodman/foundation/P5/index.html) · [See the releases](../artifacts/rodman/foundation/P5/release.png) · [Source and repeat checks](../extra_characters/_RodmanRebound/README.md)

Jack liked the [P3 foundation](rodman-foundation.md). This pass keeps its body, guard, portrait and movement. The goal is to make a pass read through both hands and a dunk read through the knee, wrist and ball. The one-bounce rule is a gameplay experiment in this build only.

## Try one match

Cold boot P5 with 8 MB RDRAM and fresh SRAM32. Pick the only bonus fighter, Rodman **0x4D**, against Fox on Dream Land.

1. Pass from touching distance, then a step farther out. Can Fox shield and reflect it from both sides? Watch for the ball starting beyond a close opponent.
2. Dunk directly at Fox, then deliberately miss on flat ground. A clean hit is a 12% downward shot. A floor miss has one short 4% upward bounce. Try to swat or shield the bounce and see who gets to the space first. Drop the rule if a miss pays better than a hit.
3. Repeat from the side platform and near the ledge. Check the helpless fall and the first step after landing. Switch to two Rodmans and overlap two shots. Watch for a ball that survives its second floor contact or a recovery jump that comes back early.

## What changed

| Action | Motion review |
| --- | --- |
| [Ground pass](../artifacts/rodman/foundation/P5/PASS_GROUND.png) and [air pass](../artifacts/rodman/foundation/P5/PASS_AIR.png) | The support hand closes around the ball from ticks 5–11. His arms extend together at tick 12, then separate. P3 held the off wrist about two ball radii away during this window. P5 holds it roughly one radius away. The ground version finishes in the P3 guard. The airborne pickup is quick and needs a check at game speed. |
| [Ground dunk](../artifacts/rodman/foundation/P5/DUNK_GROUND.png) and [air dunk](../artifacts/rodman/foundation/P5/DUNK_AIR.png) | Launch stays at tick 7. A rising knee and trailing foot open up the pose. The shooting arm reaches high at 16–17 and sweeps forward and down into the tick 20 release. Both finish on the first helpless pose. P4 held the knee too still and folded the arm early. P5 carries the motion through the wrist. |
| Special landing | The first version dipped the shoes below the floor by almost four model units. P5 uses the planted rise, keeps both feet low and ends in the guard. The game still controls when landing interrupts the dunk. |

**Rebound rule.** The original pass still ends on stage contact. A descending dunk gets a single low bounce on a floor. The ball keeps its remaining lifetime and switches to ordinary removal on the next stage contact. It loses most of its forward speed and changes from a spike to a weak upward hit. A hit, shield or successful attack clash clears it. Reflection uses the existing game routine. No catch input, recovery reset or extra projectile was added. The 16 remaining clips, including the box-out and jab chain, stay byte-identical to P3.

## Evidence and limits

- [Build](../artifacts/rodman/foundation/P5/build.json) · [Boot prerequisites](../artifacts/rodman/foundation/P5/boot.json) · [Reopened source](../artifacts/rodman/foundation/P5a/verify.log). All 26 exports reproduced. ROM SHA256 `2031b374f2bda7f02faefd955729349c61e272464c24e89d14d2668b644d2976`.
- [Readback](../artifacts/rodman/foundation/P5/checks.json) confirmed 21 clips, 27 rows, 21 exact pose joins and both selection orders with DK. [Grip and release checks](../artifacts/rodman/foundation/P5/grip.json) use the decoded hand transforms. The [animation allocation](../artifacts/rodman/foundation/P5/heap.json) is still 10,784 bytes.
- [19 compiled basketball cases](../artifacts/rodman/foundation/P5/basketball.log) covered launch, interruption, jump consumption, reflected flight, contact callbacks, independent balls and removal. In the [test drop](../artifacts/rodman/foundation/P5/arc.json) the ball reached a simulated flat floor at tick 19 after release and cleared at tick 68. Different release heights change these times.
- The viewer compares packed poses at a fixed camera. Its missed-dunk view separates the flat-floor test from the fighter. It does not simulate two-player collisions, stage geometry or fighter travel. Other combat, inherited movement and presentation were outside this review. Project64 and N64 play remain open. P3 and the daily R48 ROM are unchanged.
