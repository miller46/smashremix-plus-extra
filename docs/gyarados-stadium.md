# Giant Gyarados · G5

**[Play G5](../artifacts/gyarados/stadium/G5/GYARADOS-G5-SRAM32.z64)** · [Motion reel](../artifacts/gyarados/stadium/G5/motion.gif) · [Scrub the moves](../artifacts/gyarados/stadium/G5/index.html) · [Size comparison](../artifacts/gyarados/stadium/G5/scale.png)

Use a separate **32 KB SRAM** save. Pick **Gyarados** in the single added character slot, **0x4D**. This build leaves the daily roster pick alone. The SHA256 of the [ROM](../artifacts/gyarados/stadium/G5/build.json) is `c989369876236280b4853b7f9832210782c29502f8d66afeb54d59d5dfa68ac6`.

[Compare the three specials](../artifacts/gyarados/stadium/G5/specials.gif) or [watch the tail through one idle loop](../artifacts/gyarados/stadium/G5/tail.gif). G4 is on the left. G5 is on the right.

## First match

Let Gyarados idle for a full cycle, dash and stop again. Follow the plates between the little back fin and the tail fan. Try the red costume too. Fire Hydro Pump level and at both angles, then fire while drifting and into a shield. Watch for a break at the jaw or water hanging around after impact.

Stand on either side of Whirlpool and walk out until only the whitewater reaches. See whether the first two hits keep you near the third. Swim away from the ledge and steer Waterfall back. Watch the rear scoop at takeoff and check whether the crest reads as splashing water at full speed.

On Dream Land, stand Mario right up against the lower coil. Tap A once and let go. Do a quick Up Smash, then a charged one. Turn around and try again with Kirby. Step out until only the teeth reach, then one step farther. Hit the head during recovery.

| Input | What to watch |
| --- | --- |
| B · Hydro Pump | Aim up or down during the windup. The first pulse locks the angle. A continuous jet carries three releases on frames 10, 16 and 22. |
| Up B · Waterfall | The chin scoops on 7, the crest launches on 13. Steer at launch. The rise spends the remaining jumps and ends in special fall. [Projected arc](../artifacts/gyarados/stadium/G5/waterfall.gif) |
| Down B · Whirlpool | Two inward hits begin on 11 and 19. The burst launches on 27. Try the stall twice in the air and once more after landing. |
| A and smash attacks | Two bites, a head check at five angles, a rising crest, a tail trip and a low dash. Crunch has a stronger tip. Up Smash scoops from the ground. Down Smash hits in front, pauses and swings back. |
| A in the air | Coil in place, bite forward, lash backward with the fan, thrust upward or dive jaw-first. Test a late landing and a Z-cancel. |
| Grab | Catch low, then spit forward or sling backward. Try escape, timeout, both throws and an immediate regrab. Swap ports. |

In a mirror, use different colors. Interrupt each special, trade grabs, pick up an item, take a KO and rematch. Look for wrong colors, water sticking to either player, losing control, the camera hiding a player, or slowdown. Check that select, both wins, defeat and the name call still work after the rematch.

## Source and fit

[Stadium source](../artifacts/incoming/stadium-preferred-20261129/pokemon-stadium/130-gyarados.glb) · [Provenance and bind](../extra_characters/Gyarados/stadium.json) · [Fitted scene](../extra_characters/Gyarados/gyarados.blend) · [Three views](../artifacts/gyarados/stadium/G5/angles.png) · [Costumes](../artifacts/gyarados/stadium/G5/colors.png)

The original file retains its 50 nodes, 46 weighted joints, 31 images and seven clips. The fitted rig groups the 701 source triangles on 18 visible joints inside the 26-slot Captain carrier used by Dr. Mundo. Recessed joint covers sit under the rigid plates. The lower jaw pivots at Stadium joint 34. The player model uses RGBA16 textures with selected maps reduced for the N64. The stock icon was drawn separately. The four color tables are local to each player's display pointers.

The new animation uses two arches, independent jaws and a delayed tail wave. The source clips remain separate. Small details move with their neighboring plates and the eyes retain their fixed glare. Forward and backward swimming have distinct poses. The two fresh taps reuse the corresponding stroke for that direction.

The announcer, roar and water recordings are original Sound takes. The KO uses the falling portion of the roar slowed down. The short ascent and whirlpool use different edits of one splash. Bites and contact use native impacts. The matched sounds live in [the package](../extra_characters/Gyarados/sounds/).

## G5 review

**Hydro Pump** fires on 10, 16 and 22. Each release travels 108 units per tick, up from 54. The lifetime drops from 55 ticks to 29 to keep the far edge close to G4. A narrow stream, separate strands and moving flecks of foam leave daylight between the edges. Gyarados braces his jaw while the rest of his body absorbs the recoil. The pitch follows the new shot velocity. The first draft broke at intermediate aim. The [final geometry test](../artifacts/gyarados/stadium/G5/continuity.json) checks every tick from 10 through 34 at five angles on the ground and in the air.

**Whirlpool** winds his body through two pulls and then reverses into the launch. Each surge expands farther. **Waterfall** has a second low splash, rounded crests that turn over and fall, and droplets peeling off on the descent. Both the scoop and the launch have a fourth hitbox behind him.

**Idle** had three hinges placed one segment too far back, leaving two at the same point. The visible plates now pivot at their own Stadium joints. The smaller joint covers preserve more of the stripe. Idle uses a quiet fighter-local command list. The [joint check](../artifacts/gyarados/stadium/G5/tail.json) covers the complete 145-pose loop, including its closing frame. The compiled checks inspect both detail tables and return to idle from running in each of four colors. G4's offline preview did not reproduce an entire plate disappearing during gameplay. Verify that symptom live.

[Side-by-side stills](../artifacts/gyarados/stadium/G5/water.png) · [Attack coverage](../artifacts/gyarados/stadium/G5/match.png) · [Radius changes](../artifacts/gyarados/stadium/G5/radii.json) · [Standing reach](../artifacts/gyarados/stadium/G5/reach.json) · [Checks](../artifacts/gyarados/stadium/G5/verification.json)

The compiled attacks preserve damage over 29 routes and 257 active ticks. Normal and aerial attack radii grew about 49–55%, grab radii 37%, Hydro Pump's close coverage 64%, projectile radius 52% and Waterfall's original radii 68%. Whirlpool's outer edge measured from center grew from about 995 units to 1,680, 1,888 and 2,218 on its three beats. The standing sweep passed 292,410 samples over 95 slots. The 250 stationary free-flight projections passed at all five tested angles. All 15 offline checks passed.

| G5 offline review | Verdict and what remains |
| --- | --- |
| [Idle](../artifacts/gyarados/stadium/G5/tail.png) and [movement](../artifacts/gyarados/stadium/G5/Movement.png) | Acceptable offline. The stripe shows through more clearly and the last plate and fan bend separately. A tight turn still hides some stripe. Check the plate in a live match. |
| [Three specials](../artifacts/gyarados/stadium/G5/specials.gif) | Acceptable offline. The quick jet has distinct streaks. The updraft reads as a fountain. The larger waves briefly cover the coil. Check shields, drift, multihit links, reflections and two simultaneous casts. |
| [Ground](../artifacts/gyarados/stadium/G5/Ground.png), [air](../artifacts/gyarados/stadium/G5/Air.png) and [throws](../artifacts/gyarados/stadium/G5/Grabs.png) | Acceptable offline. The tail catches both corners of the fan on the three tail attacks. The launch and catch on moving victims need a match. |
| [Presentation](../artifacts/gyarados/stadium/G5/Acting.png), [18 transitions](../artifacts/gyarados/stadium/G5/Transitions.png) and [11 native samples](../artifacts/gyarados/stadium/G5/Reactions.png) | Acceptable offline. The new tail follows the return to idle and keeps the fan readable in the victory turn. Check actual screen changes, KO and rematch. |
| Remaining inherited motions and live play | Unreviewed. Jack's Project64 and N64 results are open. |

I reviewed sampled pose sheets for all 67 exported actions, the 338-frame motion reel and the water comparison as ordered frames. The viewer and comparisons reconstruct exported poses and project the water's travel. The in-game camera and stage collisions can change what you see.

## G4 review

The Poké Ball Blastoise blast inspired the shape. Gyarados has his own mouth spray and overlapping trails. Each trail grows into a broad blue column with foam rolling down its length. The three existing shots keep their damage, timing and aim. Waterfall flares to both sides of the rising head. Whirlpool has three surges that fold over the lower coil in time with the hits.

In the [same-scale comparison](../artifacts/gyarados/stadium/G4/water.gif), each wave travels from the crown through the belly and rear arch to the tip of the fin. The run, both jump strokes and descent now read as swimming. The head stays clear at the crest of Waterfall. The peak of Whirlpool intentionally hides part of the lower coil. I reviewed the 224-frame comparison and 338-frame [reel](../artifacts/gyarados/stadium/G4/motion.gif) in ordered frames, plus pose sheets for all 67 exported actions, [18 transitions](../artifacts/gyarados/stadium/G4/Transitions.png) and [11 inherited reactions](../artifacts/gyarados/stadium/G4/Reactions.png). The remaining inherited states, paired victims and full-speed gameplay still need review.

All 14 offline checks passed. The [water check](../artifacts/gyarados/stadium/G4/continuity.json) found no gap along the jet axis in 150 stationary side projections from frame 14 through 38, across three angles on the ground and in the air. The check assumes free travel. Drift, shields, reflections, stage contact and the cost of two simultaneous sprays still need Project64 and N64 tests. The reach sweep covered 292,410 standing overlap samples across 95 slots. The idle pose on frame 26 measures 1,719 units with the new body wave.

[Verification](../artifacts/gyarados/stadium/G4/verification.json) · [Active frames](../artifacts/gyarados/stadium/G4/contact.json) · [Standing overlap](../artifacts/gyarados/stadium/G4/reach.json) · [Throws](../artifacts/gyarados/stadium/G4/release.json) · [Jump orientation](../artifacts/gyarados/stadium/G4/orientation.json)

The viewer reconstructs poses from the installed motion data. Side-view circles show projected hitboxes and a standing Mario at 450 units. The reel projects projectile travel and the vertical recovery. The tests run selected compiled instructions with simulated engine calls. They do not establish actual knockback, multihit links, moving or crouching targets, stage collision, ledge catches, shield behavior, performance or rematches. Jack's Project64 and N64 results are open.

## Earlier builds through G3

The seven [planned milestones](gyarados-stadium-plan.md) were combined into three scoped builds. G1 established the complete kit. Its tail contact missed the outside corner and the humanoid roll put the head below the stage. G2 split the striking fan across two volumes, used the lower jaw hinge, lifted the roll and moved the head into the second jab. The forward stroke still moved mostly at the jaw. G3 increased the head's vertical travel from 34 to 151 local units, added a delayed fan flick and gave both rolls, tech, get-up, pickup and two reactions their own poses.

**G3 visual review.** The low scoop, broad tail fan and rise into spray read clearly in sequence. Crunch and the low tilt are closest in profile, with Crunch distinguished by the longer windup and reach. The turn folds into the camera and the roll now stays above the floor in the sampled poses. The rigid joint covers are still visible on tight bends. Keep an eye on early down-air landings and the apparent grip on small victims.

I reviewed the 304-frame reel as ordered frames, all 67 actions in the exported pose sheets, 18 transitions and 11 sampled native reactions. This leaves full-speed gameplay, paired victim animation, remaining inherited states and screen-to-screen transitions open. [G1 and G3 side by side](../artifacts/gyarados/stadium/G3/polish.gif) · [Contact comparison](../artifacts/gyarados/stadium/G3/match.png) · [Transitions](../artifacts/gyarados/stadium/G3/Transitions.png) · [Reactions](../artifacts/gyarados/stadium/G3/Reactions.png)

**Measured in G3.** The idle height on frame 26 is 1,671 units versus 1,338 for Giga Bowser and 1,677 for Dragonite D7 in his own build. All 12 offline checks passed, including 29 attack routes over 257 active ticks, three fresh-input jump states, 28 aim cases, four throw directions and facings, and 292,410 standing overlap samples across 95 fighter slots. The extra range sweep found no internal gaps against Mario or Kirby for grab, jab, Up Smash, Crunch, down tilt or level Hydro Pump at 25-unit intervals.

## Rebuild

Use [scripts/build-gyarados.ps1](../scripts/build-gyarados.ps1) with an unused G number and `-Preview`. Use `-Refresh` to refresh the private build tree. The wrapper uses the shared resource lease, existing locked tools and canonical InputDelay source. It preserves versioned output directories.

For edits, keep the scene, profile, animation bindings, moves and package together. The [fighter scripts](../scripts/gyarados/stadium) read the supplied GLB and native Dr. Mundo bank inventory. Run import_stadium, body and compat in order. Run scene.py in Blender 5.2, then package.py. Run each heavy job once through scripts/heavy_resource.py. The full preview also needs the local unpacked source and matching bank report. The side-by-side previews use the saved G4 reference under artifacts/gyarados/stadium/G4. Keep the Sound originals and study outputs in ignored storage. The [design plan](gyarados-stadium-plan.md) records the original milestones.
