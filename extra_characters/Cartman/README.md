# Eric Cartman · South Park 64

**[Play C04](../../artifacts/cartman/C04/candidate/CARTMAN-C04-SRAM32.z64)** · [Three gulps](../../artifacts/cartman/C04/beefcake.gif) · [Compare C03 and C04 at the same scale](../../artifacts/cartman/C04/index.html#DTILT) · [Offline checks](../../artifacts/cartman/C04/candidate/receipt.json)

Cold boot with 8 MB RDRAM and fresh SRAM32. Keep it separate from the R53 save and old states. Cartman is the only extra, ID `0x4D`. C04 is 62.5 MiB. SHA-256 `a74139c47eb75afa1dfcb9a8769233f9842282dc7f5254ecad92095ec85dece6`.

## One match on Dream Land

Pick two Cartmans in different [coat colors](../../artifacts/cartman/C04/lineup.png). Use normal size and turn off items. Let one finish Down B three times while the other stays small. Compare their baton reach. Try interrupting another gulp and landing halfway through one. Jump below the edge and use Up B after spending the second jump. Swap sides, grab and throw each other both ways. KO the big Cartman and check his size on the platform. Rematch and check both players again.

| Input | What to look for |
| --- | --- |
| Down B · Weight Gain 4000 | He tips the tin into his mouth, yells “Beefcake!” and flexes. Each completed gulp raises his size from normal to 1.25×, 1.50× and finally 1.875×. A fourth gulp gives no extra size. |
| B · Police baton | Wind up and swing straight ahead. Active on ticks 13–18. Base damage is 14% on the ground and 12% in the air. |
| Up B · Gas blast | A green puff fires him up and slightly forward on tick 5. The rising hit does 11% at normal size. He flails on the way down and needs to land or catch a ledge. |
| A and directions | Two alternating mitten jabs, a shin kick, a running headbutt, a two-handed belly shove and five aerials. Down smash hops into a seated thump on both sides. |
| Grab and throw | Hoist with both hands. Forward releases on tick 16 for 8%, back on tick 18 for 9%. |
| Taunt | He points at the other player and demands respect for his “authoritah.” |

Jack's model and the repeated growth are the brief. The timing, cap, other moves and balance are first-playtest choices. The tin references the [Weight Gain 4000 episode](https://southpark.cc.com/video-clips/qnqqs4/south-america-94-pound-beefcake). There is no Down B hitbox. Both versions take 62 ticks and grant one size step at tick 26. Interrupting or landing before that point costs the gulp. Growth lasts for this stock. The reset runs on native death and revival states.

**Balance watch.** The first gulp already switches on Remix's giant damage bonus (about 1.3×) and 48 extra points of passive armor. Further gulps increase his size and reach. His larger hurt area, speed and knockback response also follow the engine's size rules. The combination could be too strong. Try a jab against him after one gulp before judging the cap. Preset giant and tiny modes block growth. An item that changes size can replace it.

## Source and presentation

- Jack supplied the Nintendo 64 OBJ, MTL, face variants and parkas in [this archive inventory](source.json). Credit to Hell Inspector (Hawkodile) per the included readme. The ZIP contained no rig, moves or audio. [Original and fitted views](../../artifacts/cartman/C04/fit.png) use the same front and side camera. The 115-vertex, 212-triangle model keeps its broad jacket, low hat and short limbs. The fit closes the sleeve seams and resamples the coat tile to 64 × 32.
- [Packed Blender scene](cartman.blend), [profile](profile.json), [bindings](bindings.json) and [marker and clip hashes](animation_sources.json) belong together. The Captain-compatible rig uses independent rigid head, mittens, boots and props. Six mixed motion files keep their native parent tracks, including the backward double jump rotation. The costume and expression changes act on each fighter's own display pointers.
- Four [original synthetic voice clips](audio.json) from OpenAI Sound cover effort, hurt, the gulp and taunt. They were sped up by 1.27× and encoded at 16 kHz. The decoded lines were checked in isolation. The separate announcer take was unavailable, so selection uses the appender's generic “Bonus Character” fallback. Menu pronunciation, in-match mix, crowd and KO audio still need listening in play.

## C04 review

I sampled all 62 authored clips in filmstrips from the decoded motion data. C04 changes just the down tilt from C03. The other 61 clip binaries, model, events and bindings match. The [viewer](../../artifacts/cartman/C04/index.html) plays at 60 ticks per second and can pause, step and turn the camera. These are local poses. Timing at speed in a match, stage travel, sound and the transitions chosen by the engine still need live review.

| Group | Verdict and evidence | Still to check in a match |
| --- | --- | --- |
| Selection, entry, idle, win, loss and taunt | **Acceptable offline.** [Menu and movement](../../artifacts/cartman/C04/poses-1.png) show the sideways glance, then both arms go up on confirm. He points during the taunt and slumps on defeat. The first win repeats the flex with a hop. The second win is quieter and harder to read. | Change color, back out, confirm P2, interrupt the taunt and play through results. |
| Walk, dash, brake, turns, crouch | **Acceptable offline.** The coat rocks with short steps and tilts back on braking. [Turns and jumps](../../artifacts/cartman/C04/poses-11.png) show the belly leading the reversal. The low hem hides part of the slow walk. | Consecutive reversals and sliding under stage friction. |
| Jumps, falls, landings | **Acceptable offline.** The first jump lifts his arms and the special fall has a wider flail. The backward double jump keeps the native spin. [Full arc](../../artifacts/cartman/C04/poses-21.png) with extra space below the local origin. | Fast fall, long drops, platform landings and late cancels. |
| A attacks and down smash | **Acceptable offline.** [Tilt comparison](../../artifacts/cartman/C04/index.html#DTILT) shows the shoe hitting higher on ticks 10–13. [Down smash](../../artifacts/cartman/C04/index.html#DSMASH) spreads both boots on 15–20. In the [C03 replay](../../artifacts/cartman/C03/candidate/seat.json) Mario and Kirby each took 16% and flew away in opposite directions. | Uneven jab inputs, shield interaction, charge release and the same moves at full size. |
| Aerials and throws | **Acceptable offline.** [Forward air](../../artifacts/cartman/C04/poses-41.png) leads with the hat. Back air leads with his rear. [Throws](../../artifacts/cartman/C04/poses-51.png) separate at the heave. The rising mitten briefly crosses his face. The pull and both releases held attachment in both directions across 102 [samples](../../artifacts/cartman/C04/candidate/paired.json). | Grab a giant with a small Cartman, mash out, reverse roles, re-grab and land during aerial startup. |
| Neutral B | **Acceptable offline.** The [baton](../../artifacts/cartman/C04/specials.png) draws past his face and snaps level across the first hit window. C02 hit Mario for 14% at normal size and Kirby for 18% after one gulp. | Tip reach against a shield and late air-to-ground interruption. |
| Up B | **Acceptable offline.** He throws his head back above the puff, then his arms flail. C02 reached the Dream Land platform from rest. The C04 [callbacks](../../artifacts/cartman/C04/candidate/specials.json) give the same launch in both facings. | Ledge pickup from low and wide starts, with and without growth. |
| Down B | **Acceptable offline.** The label turns into view before the gulp and both mittens clear his grin. [Three uses](../../artifacts/cartman/C04/beefcake.gif) illustrate the size steps from [compiled checks](../../artifacts/cartman/C04/candidate/growth.json). The GIF repeats poses at the tested scales. | Taking a real hit during the gulp, mixed-size grabs, a KO and rematch. |
| Inherited reactions and items | **Needs work.** The [reconstruction](../../artifacts/cartman/C04/reactions.html) covers 120 of 134 inspected rows, including damage, stun, rolls, techs, get-ups, ledge, item and revival poses. The native shoulder turns often hide his face and mittens. Item use has the weakest silhouette. | **Unreviewed** in this viewer are the [14 unresolved rows](../../artifacts/cartman/C04/candidate/inherited.json), including held shield and capture wait. Some are engine-driven. The authored entry has a separate preview. Held item alignment, screen KO and actual respawn need live inspection. |

All 15 [sampled joins](../../artifacts/cartman/C04/continuity.json) have matching joint positions at the selected ticks. These include dash into run, jab into jab, grab into pull and both throws, Up B into special fall and landing into idle. This check does not measure the velocity change or test every interrupt.

**Next.** Project64 and N64 play are both pending. Start with the two-controller match above. Pay closest attention to the first gulp's armor, then ledge pickup and grab alignment at the cap.

## Development checkpoints

- C01 was a private baseline. The [original and fitted mesh](../../artifacts/cartman/C01/fit.png) use the same camera. The yellow hat tip and both coat seams needed repairs during packing. The name, movement and first 54 bindings built at 0x4D on legacy32, SHA256 `2b4eb9f2317202a07ad187ddb83850f1932bbea4b960168aa881a7bce38ed1d9`. Temporary attacks and inherited B moves.
- C02 added all three specials, A attacks, throws and acting. [ROM checks](../../artifacts/cartman/C02/candidate/build.json) · [Growth](../../artifacts/cartman/C02/candidate/growth.json) · [Review](../../artifacts/cartman/C02/index.html). 0x4D, legacy32, SHA256 `8e3796fb9b7922720ce9fa14671933f2b81cae25f28feed7629e0079f496cedd`. All 76 installed routes match. The baton struck Mario for 14% and an independent gulp raised the other Cartman's scale from 0.73 to 0.9125 in the offline Dream Land fixture. The raw preview initially displayed all props at once. The review now applies the action windows tested on the compiled display callback. This pass left a mitten in front of the flex, a turned-away tin label and a stale menu portrait. [Dream Land](../../artifacts/cartman/C02/candidate/battle.json) also showed the enlarged baton doing 18% to Kirby. Up B rose 1,569 units, then he landed on a platform. No Project64 or N64 acceptance.
- C03 rebuilt the portrait, improved the jacket hem and flex and lowered the up smash contact band. [Build](../../artifacts/cartman/C03/candidate/build.json) 0x4D, legacy32, SHA256 `2be6de5e1b6845a6826fde4d5bfb39b75c61696e417e53028ee5285148e37257`. The [comparison](../../artifacts/cartman/C03/index.html#DSP_GROUND) shows both mittens clear of his grin. [Spacing](../../artifacts/cartman/C03/candidate/spacing.json) still puts the low shoe poke under DK. Raise the boot.
- C04 raises the boot to the shin and keeps the same damage, hitbox and timing. The [DK spacing study](../../artifacts/cartman/C04/candidate/spacing.json) went from a 59.9-unit gap to 17.1 units of overlap at close range. The [offline Dream Land replay](../../artifacts/cartman/C04/candidate/kick.json) confirmed the kick for 8% at a separation of 323 units. C04 is the one to try.

## Rebuilding

The [scale runner](../../scripts/cartman/scale_runner.py) uses the full local attachment path and verifies the ZIP's SHA-256 before import. Use `author` for a new import. It replaces the fitted scene. To keep hand edits use `export`, which reopens the packed scene. The Blender 5.2 pipeline uses this checkout's BaseHuman and Blitz exporters, the local `scripts/ninja_gait_pose.py` and `scripts/ninja_gait_export.py` helpers and `scripts/ninja_rebuild/raster.js`. These shared local files, including translation support in the modified Blitz exporter, are outside the Cartman checkpoint.

To rebuild the matched package without Blender or the attachment, run the following from PowerShell in the repo root, choosing an unused version. This creates a separate private ROM. Keep the original game and locked environment in their normal project locations.

```powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
$lease = (Resolve-Path scripts/heavy_resource.py).Path
$runner = (Resolve-Path scripts/cartman/scale_runner.py).Path
& $py -B $lease --task "Cartman build" --timeout 1800 -- $py -B -u $runner C05 compile
```

`compile` checks the manifest and assembles only. A full `export` also regenerates the motion review and runs the compiled checks. After that run, use the same lease in separate commands for `scripts/cartman/battle.py C05 --kick` and `scripts/cartman/receipt.py C05`. Other offline match options are `--seat` for down smash, `--throws` for throws or no flag for the baton, growth and recovery. Keep the same candidate directory for checks on a build. Save the version and ROM hash with any manual report.
