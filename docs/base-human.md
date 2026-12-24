# Base Human · H04

**December 24 · [Three-person test ROM](../artifacts/base-human/H04-input/H04/BaseHuman-H04-SRAM96.z64) · [Compare H04 and H03](../artifacts/base-human/H04-input/H04/index.html) · [Full minute of motion](../artifacts/base-human/H04-input/H04/complete.gif) · [Throw pairs](../artifacts/base-human/H04-input/H04/pairs.gif)**

Use a fresh **SRAM96** save for this roster. Keep the daily R44 save separate. H04 adds three people to the regular Remix fighters. All three use the same [editable rig and library](../extra_characters/_BaseHuman/README.md). The [plan](base-human-plan.md) keeps their proportions, outfits and optional gestures separate from the common moves.

| Select | Appearance | Scale | Taunt | Fitted scene |
| --- | --- | ---: | --- | --- |
| Core · 0x4D | Red shirt, cropped hair | 1.05 | Beckon | [Core](../artifacts/base-human/H04-input/fighters/Core/core.blend) |
| Stout · 0x4E | Blue jacket, glasses and beard | 0.92 | Beckon | [Stout](../artifacts/base-human/H04-input/fighters/Stout/stout.blend) |
| Tall · 0x4F | Teal shirt, high curls | 1.16 | Raised fist | [Tall](../artifacts/base-human/H04-input/fighters/Tall/tall.blend) |

## First match

Pick Tall and Stout on Dream Land. Walk past each other, reverse a sprint and watch the trailing arm. Try two quick jabs, all three forward kicks and both hits of down smash. Double jump backward, land a down air and immediately run. Grab, hold, throw both ways and grab again. Check that both players can jump after release. Swap sides and bring Core into the rematch.

Watch whether Tall punches over Stout, whether the rear sweep hits where the heel appears and how the pair separates in the back throw. The changed poses move the bones carrying the hitboxes. Attack timing, damage, character weight and movement settings stayed unchanged. The live match determines effective reach.

## H04 motion review

Use **Play all** in the viewer or choose a move. Pause and switch between H03 and H04 on the same tick. Both use the same meshes, scale, camera and backward jump rotation. The original H03 viewer omitted that parent rotation. The [short reel](../artifacts/base-human/H04-input/H04/motion.gif) samples highlights. The full reel samples every other native tick at nominal speed, repeats loops twice and shows all 54 slots per body. The cuts in these reels do not simulate action selection.

| Reviewed on all three | Offline verdict |
| --- | --- |
| [Guard, three walks, dash, run, brake and both turns](../artifacts/base-human/H04-input/bodies0.png) | The shoulders counter the knee drive. The trailing hand clears Stout's coat. The springy sprint looks convincing in place. Stage travel and the reversal at tick 19 need a match. |
| [Crouch, hold, rise, jump preparation, four jumps, two falls and light and heavy landings](../artifacts/base-human/H04-input/bodies1.png) | The guard folds at the hips. The backflip tucks and opens before the shared fall pose. The heavy landing has a deeper knee bend and a later shoulder recovery. |
| [Both jabs, directional tilts, dash attack and smashes](../artifacts/base-human/H04-input/bodies2.png) | The cross now drives from the hips and the uppercut rises out of a crouch. The high, middle and low kicks separate clearly. Both halves of down smash reach beyond the supporting boot. The [dash-attack sole](../artifacts/base-human/H04-input/H04/motion-checks.json) dips up to 3.58 model units below the reference floor on Tall, less than one pixel at reel scale. |
| [Five aerials and five matching landings](../artifacts/base-human/H04-input/bodies3.png) | The split kick, forward snap, rear heel, overhead punch and stomp have distinct outlines. The down-air recovery takes the most weight. The forward and backward landings turn opposite ways. The rear sleeve still touches Stout's coat on the back-air landing. |
| [Grab, pull, throws and acting](../artifacts/base-human/H04-input/bodies4.png) | The grab miss relaxes, the pull settles into either throw and the forward knee carries the release. The back throw reads tightly from the side. At [tick 12 from the front](../artifacts/base-human/H04-input/H04/cross-12.png) the partner passes beside the shoulder. |
| Selection, entrance, taunts, victories and loss | Selection changes from relaxed to ready. The entrance has a cuff check. The beckon and Tall's fist lift read differently. The first victory shadowboxes, the second pumps a fist. The loss is a small bowed exhale. The menu hold is intentionally quiet. |

I inspected the decoded motion sequences and contact poses against H03 and checked the [source](../artifacts/base-human/H04-input/H04/source.png) and [fitted](../artifacts/base-human/H04-input/H04/fitted.png) front and side views. The full 60.57-second reel ran on its recorded clock. Visual review used timed samples and closer pose sequences. Continuous gameplay pacing, slopes, interruptions, landing partway through an attack and camera-dependent contact still need Project64 or N64 play. Inherited specials, shield and evade, hurt and get-up, ledge, items, KO and rebirth were outside this shared library pass.

## Evidence

- All 54 installed slots changed for each fighter. All durations, loop flags and event markers match H03. **53 streams match byte for byte across bodies.** Tall's salute is the sole override. The [Blender comparison](../artifacts/base-human/H04-input/shared/precision.json) covers 2,729 poses from all 55 source Actions. The largest position difference after packing was 1.54 model units or less before scale.
- [67 joins per body](../artifacts/base-human/H04-input/H04/junctions.json) include the tick 12 jab cancel, tick 7 grab, tick 4 launch, selected full-length transitions and loop seams. The maximum distance between corresponding visible joint origins was 0.665 units or less after scale. [Approximate torso checks](../artifacts/base-human/H04-input/H04/arm-clearance.json) found no deep arm intrusions. They do not test every triangle pair.
- [Boot prerequisites](../artifacts/base-human/H04-input/H04/boot.json), [204 compiled routes](../artifacts/base-human/H04-input/H04/routes.json), model and animation bytes, [eight save tests](../artifacts/base-human/H04-input/H04/save.log) and allocation checks passed. The 100-slot scans reported 11,392 motion bytes each for [Core](../artifacts/base-human/H04-input/H04/Core-heap.json), [Stout](../artifacts/base-human/H04-input/H04/Stout-heap.json) and [Tall](../artifacts/base-human/H04-input/H04/Tall-heap.json).
- [12 compiled release sequences](../artifacts/base-human/H04-input/H04/release.json) returned to grab search. Forward releases at tick 16 for 8 damage and back at tick 18 for 9. [918 attachment samples](../artifacts/base-human/H04-input/H04/paired.json) covered all nine size combinations in both directions. The separate paired animation uses the installed CapturePulled and Thrown2 poses with a fixture clock through release. The target's live status changes, flight and a second catch remain open.

[H04 build and SHA-256](../artifacts/base-human/H04-input/H04/build.json) · `822c1798cda2d390e3250810ff355bb2be638d52a324f44175a8aebf6dc2e175` · [Previous H03 build](../artifacts/base-human/H03/build.json)
