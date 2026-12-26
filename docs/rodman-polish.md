# Dennis Rodman · P10

[Play P10](../artifacts/rodman/foundation/P10/RODMAN-P10-SRAM32.z64) · [Compare with P8b](../artifacts/rodman/foundation/P10/index.html) · [Motion reel](../artifacts/rodman/foundation/P10/court.gif) · [Name call](../artifacts/rodman/foundation/P10/announcer.wav) · [Source and rebuild](../extra_characters/_RodmanCourt/README.md)

Cold boot this separate one-fighter build with **8 MB** and fresh **SRAM32**. Pick Rodman **0x4D** against Kirby on Dream Land. Keep the daily roster save separate.

## Try this first

1. Stand just in front of Kirby and use **Down B**. The old five-frame forearm check left the ball idle. Now Rodman squats into a two-handed overhead slam. The ball comes down in front and the floor hit covers both sides. You get one 13% hit. Try the same move facing away.
2. Press **Down B in the air**. He drives down from tick 10 through 19. The descending ball spikes and the low hit covers the front. Try it over the stage first. There is no jump refund. Look for the arm swing and bent knees after impact.
3. Tap **A, A, A** for a low strip, a cross and a rising two-hand shove. Each tap is a new press. Try holding A to compare. Hits are worth 3%, 3% and 6%. The follow-up windows are ticks 8–13 and 9–14. A moving opponent can escape.
4. Jump once, then twice. Watch the shooting arm open and the shoes lower before touchdown. Compare with the spent, forward-leaning fall after **Up B**. A clean dunk still hits for 12%. A miss can bounce once for 4%.
5. Try **neutral B** against a shield and a reflector. The ball is 85% larger in diameter in his hands and in flight. Its floor clearance grew from 42 to 75 game units. Check the extra reach against a short character and beside a platform.
6. Pick two hair colors. Check the label and name call on selection, the stock icons after respawn and the call again after a win. Rematch.

## Motion review

[Down B](../artifacts/rodman/foundation/P10/slam.png) · [Grip](../artifacts/rodman/foundation/P10/grip.png) · [Jabs](../artifacts/rodman/foundation/P10/jab.png) · [Jump and fall](../artifacts/rodman/foundation/P10/fall.png) · [Landing](../artifacts/rodman/foundation/P10/landing.png) · [Selection](../artifacts/rodman/foundation/P10/selection.png) · [Roster lettering](../artifacts/rodman/foundation/P10/names.png)

At the same camera scale, P8b stayed upright through the jab and Down B. In P10 both begin in guard. The strip reaches low, the opposite shoulder leads the cross and the final shove rises. Down B goes from overhead to shoe height. The first candidate stopped about 42 units too high. The [final wrist trace](../artifacts/rodman/foundation/P10/grip.json) puts the ball center at 75 units on the impact frame. The contact sound and shake share that frame. The dunk landing is deeper than either regular landing.

[Close attacks](../artifacts/rodman/foundation/P10/rimwork.png) · [Tilts](../artifacts/rodman/foundation/P10/strips.png) · [Smashes](../artifacts/rodman/foundation/P10/paint.png) · [Aerials](../artifacts/rodman/foundation/P10/air.png) · [All P8b controls and retained moves](rodman-court.md)

Back air starts looking behind him sooner. The largest single-tick joint movement fell from 253 to 103 units. Neutral air went from 224 to 94. Dash attack keeps the fist below his chin. The sharpest beat is still the fast downswing on Down B. The new select loop gives him time to spread his arms, knock his chest and nod. The earlier version crossed the body too fast. The [plate comparison](../artifacts/rodman/foundation/P10/lettering.png) shows the move to the roster font and shadow. Single-player has its own 48-pixel width.

The player uses decoded joint and texture data at 60 ticks per second, with both versions aligned by phase. The camera stays fixed. Stage travel, hitstop and input timing change what you see during a match. Idle, walks, running, throws, ledge poses, reactions, taunt and results acting keep their P8b takes. They had no new frame-by-frame acting review. Native actions outside the 80 bindings also remain unchanged.

## Evidence

- [ROM receipt](../artifacts/rodman/foundation/P10/build.json) · [Allocation](../artifacts/rodman/foundation/P10/heap.json) · [Routes and transitions](../artifacts/rodman/foundation/P10/checks.json) · [Reopened export](../artifacts/rodman/foundation/P10/reopen.json). The saved scene and package reproduce 150 inputs. All 95 animation assignments resolve. Of 83 transitions, 71 are exact and 12 differ by less than half a game unit after rotation packing. Both select orders with Donkey Kong fit.
- [Match trace](../artifacts/rodman/foundation/P10/floor-test/ticks.json). Two Rodmans fought two Kirbys in one offline Dream Land update loop. The fixture enters the real Down B and jab setters after settling. Kirby took 13% at tick 13 and no extra damage through the end of the slam hit window. The other Kirby took 3% from the opening jab. The jab returned to idle. The test covers 29 updates after move entry, with no rendering or physical input.
- [Move checks](../artifacts/rodman/foundation/P10/floor.json) include all three jab scripts, ground and air slams, the packed name pointer and 181 callback cases. [Basketball](../artifacts/rodman/foundation/P10/basketball.log) passed 19 cases. In the [flat-floor fixture](../artifacts/rodman/foundation/P10/arc.json) the first touch at tick 18 reduced the shot from 12% to 4%. The second at tick 67 ended it. [Both throws](../artifacts/rodman/foundation/P10/wrist.json) released once in both facings.
- [Presentation checks](../artifacts/rodman/foundation/P10/court-tests.json) located the converted Hangtime sample in the ROM and confirmed both name triggers use sound 0x609. The player exercised 81 choices and 485 canvas draws offline. The source recording came from the supplied N64 version. The speaker credit is unconfirmed.

Project64, hardware, real controls, the live mix, the complete jab string against a moving player, air Down B at a ledge and full-roster integration remain open.
