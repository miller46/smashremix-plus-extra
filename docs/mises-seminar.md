# Ludwig von Mises · The Seminar

Ludwig has found an error in your argument. He raises an index finger, consults *Human Action* and applies the whole book at once. He takes this very seriously.

[Play L7](../artifacts/mises/seminar/L7/MISES-L7-SRAM32.z64) · [Watch L5 and L7 side by side](../artifacts/mises/seminar/L7/polish.gif) · [Scrub every action](../artifacts/mises/seminar/L7/index.html) · [Sweep and fall poses](../artifacts/mises/seminar/L7/changes.png)

## First match

Cold boot with **8 MB RDRAM** and a separate **SRAM32** save. Pick **Mises** in the single bonus slot **0x4D**. Keep the full roster and its SRAM96 save separate. The scoped ROM and previews live in the local artifacts folder.

Start on a high platform. Jump off once, then try a double jump and let him fall without fast-falling. Watch him reach for balance as his feet switch places. Now use Up B high up. The book should rock overhead as he dangles below it, then fold to his chest on landing. Try the same moves closer to the floor.

Stand just to either side of a stationary opponent. Down smash now carries the book through a low turn, striking in front on ticks 9–13 and behind on 21–25. Try holding the charge. Check whether both contacts read at match distance. Compare a forward smash whiff with a clean hit. The extra weight comes from the body and impact cues. Damage and active windows are unchanged.

| Input | Move | What to look for |
| --- | --- | --- |
| B | Compound Interest | The finger pokes for 2%, the cover checks for 4%, the spine swings for 12%. Try drifting through the string. The opponent can move between swings. |
| Up B | Inflation | A book-first rising hit for 10%. He tries to glide under the cover during helpless fall. Watch the book fold back to his chest on landing. |
| Down B | Market Correction | The floor slam deals 16% out front and 12% in the secondary shock. Try standing behind him. |
| Air Down B | Market Correction | A short stall, then a drop. The front spikes for 15%. A landing during the move keeps the attack clock running. |
| A, A | Objection | Finger first, book second. Try walking into a tilt, charging a forward smash, then sweeping both sides with down smash. |
| Jump + A | Aerials | Neutral spreads both shoes, forward arcs the book, back kicks over his shoulder, up points skyward, down stamps. |
| Grab and direction | Dismissal | Point them out of class or send them overhead. Grab the same opponent again immediately. |
| Taunt | Check the citation | Read a passage, then point twice for emphasis. |

Put a second player on DK on Dream Land and swap ports. Compare a whiff with a real hit, try shielding between the three installments, land during the dive and recover from below the ledge. Try mirror picks in [different jackets](../artifacts/mises/seminar/L7/jackets.png). Listen for the call, check both result poses, then rematch. **Project64 and hardware gameplay are open.** Watch for excessive knockback, a missing follow-up at ordinary range, a bad landing or a frozen hold.

## Source and direction

The [matched package](../extra_characters/_MisesSeminar/Mises/) adapts the supplied first edition. It keeps its body, hand-bound book, 26-joint armature, profile and seven original source actions. The new edition gives him a wider stance, expressive eyebrows, white moustache and hair, a waistcoat chain, pocket square, red tie, cuffs, dress shoes, a raised finger and an unlettered red book with narrow gold borders. The right hand lectures and grabs. The left keeps the book. The close-range moves reward committing to an argument. Overextend and the book takes a while to put away.

The new 69 editable actions and their bindings include both forms of all three specials, the post-launch fall and landing, locomotion, 22 attacks including angles, five aerial landings, grab and pull, both throws, taunt, entrance, two selection actions, three wins and a loss. Two reluctant claps end in a facepalm. Menu, movement and combat share the same model. The four jackets use immutable per-actor display lists. Common system reactions and handling still use the underlying Falcon-compatible runtime. The sound effects comprise an original book impact, in-game cues and a cut of existing announcer phonemes. No historical voice recording is used.

## What was checked in L7

SHA-256 `6232be6da37ab7dbfd2543f182a38ac4f43c03421ec5c6d3415e0f6e661d5a18`. The [build receipt](../artifacts/mises/seminar/L7/build.json) lists the matched inputs.

Blender reopened the saved scene and reproduced the exports. Of the 69 authored actions, 56 changed from L5. All 76 compiled routes and 69 clips matched. The plain cover removed 320 triangles, leaving 2,568. The boot and motion allocation checks, the portrait, both port orders against DK, eight costume changes across two actors and the ground and aerial special callbacks passed.

The [compiled attack tables](../artifacts/mises/seminar/L7/contacts.json) retain L5’s damage and active ticks for all 29 windows across 26 scripts. Both [book paths](../artifacts/mises/seminar/L7/sweep.json) cross the match plane with a 139-unit hit radius. At ticks 11 and 23 the center is 318 units forward and 327 units behind, 123 and 143 units off the floor. This checks the swing against its hitbox. A real target can move or shield.

The [fall playback check](../artifacts/mises/seminar/L7/native-falls.json) runs the ROM’s body loader and animation update with the selected action and mapped joint data. It compares each of 25 body joints with the decoded tracks on every tick through two cycles of normal fall, aerial fall and special fall. All 195 poses matched exactly. The check starts inside each fall. Actual input, the point of transition and the height above the floor require play. The [side-by-side measurements](../artifacts/mises/seminar/L7/movement.json) also include the final third of each jump and Up B.

### Motion review

The review covers all 69 authored actions in eight timed previews, using frame sequences and front and side views. The previews repeat each loop twice. The local renders sample the exported tracks at 30 frames per second on a 60-tick clock. They show pose and timing in place. Stage displacement, live input, hit pause, effects and collision still need play. [108 loop and transition checks](../artifacts/mises/seminar/L7/seams.json) covered jumps into falls, both Up B exits, attacks returning to their stance, landings, turns, throws and menu changes. The largest joint offset at a tested join was 0.492 model units. Arbitrary cancels and landing at every possible frame remain open.

| Group | Artistic verdict | Next check |
| --- | --- | --- |
| [Footwork](../artifacts/mises/seminar/L7/Footwork-motion.gif) | Acceptable offline. The book stays close in a walk. The longer stride, pumping elbow and visible brake distinguish a run. | Look for sliding at actual stage speed. |
| [Jumps and falls](../artifacts/mises/seminar/L7/Flight-motion.gif) | Acceptable offline. He reaches back, switches knees and looks down before the jump ends. He leans farther forward on the second descent. | Short hops, drifting and fast-falls. |
| [Ground attacks](../artifacts/mises/seminar/L7/Floor-motion.gif) and [angles](../artifacts/mises/seminar/L7/Angles-motion.gif) | Acceptable offline. A front-foot plant leads the forward smash. The sweep stays below the knee on both sides. The low forward smash has the fastest change from windup to contact. | Check that swing at normal speed and sweep spacing against a small target. |
| [Aerials and landings](../artifacts/mises/seminar/L7/Airwork-motion.gif) | Acceptable offline. The forward arc carries the book low, the back kick hooks down and the two-foot stamp folds into a deeper landing. | Early touchdown during each attack. |
| [Specials](../artifacts/mises/seminar/L7/Specials-motion.gif) | Acceptable offline. B escalates from finger to cover to spine. After Up B he hangs under the wobbling book. Down B rebounds after the floor strike. | Try shielding between hits and landing during the dive. |
| [Throws and taunt](../artifacts/mises/seminar/L7/Throws-motion.gif) | Acceptable offline for solo acting. The book pulls out of the way on the forward release. The [paired poses](../artifacts/mises/seminar/L7/pair.png) still overlap in projection during the close mirror hold. | [Four re-grabs](../artifacts/mises/seminar/L7/release.json) and [six attachment sequences](../artifacts/mises/seminar/L7/paired.json) passed. Check depth, victim flight and live control. |
| [Selection, entrance and results](../artifacts/mises/seminar/L7/Curtain-motion.gif) | Acceptable offline. The raised finger and the two reluctant claps into a facepalm still read clearly. The [cover comparison](../artifacts/mises/seminar/L7/comparison.png) shows the simpler book. | Check framing and announcer in a rematch. |
| Inherited shield, dodge, hurt, knockdown, ledge, item, KO and rebirth actions | Unreviewed in L7. | Watch the book in the common poses. |

## Earlier builds

[Seminar L5](../artifacts/mises/seminar/L5/MISES-L5-SRAM32.z64) is Jack’s comparison build. The jump and Up B clips ran long enough to hide much of the descent. L5’s fall loops varied too little to read reliably. Its down smash alternated two kicks and its book had initials on both covers. The [R48 comparison](../artifacts/mises/seminar/L5/comparison.png) shows the first visual redesign.

## Build and maintenance

The edition stays under an underscore folder so automatic roster builds continue to use the old package. Keep the scene, profile, binding map, matched resources and runtime together. The older signature pipeline targets the old Mises. The [scripts](../scripts/mises/seminar/) use the locked project environment, the local supplied game files, Blender 5.2 and Node. Use an unused version directory for a new build. Run one job at a time.

```powershell
.venv/Scripts/python.exe scripts/heavy_resource.py --task "Mises checkpoint L9" -- .venv/Scripts/python.exe -B -u scripts/mises/seminar/replay.py L9
.venv/Scripts/python.exe scripts/heavy_resource.py --task "Mises playback L9" -- .venv/Scripts/python.exe -B -u scripts/mises/seminar/viewer.py L9
```

`replay.py` stages an isolated copy, reopens the saved scene, verifies its exports byte for byte, builds and checks the ROM. For a fresh procedural edition, first initialize the workspace with `stage.py stage L10`, then run `candidate.py L10` under the same wrapper. The procedural route starts from the first edition. Preserve manual Blender edits through the saved scene route. The local viewer uses the packed geometry and decoded body tracks. It omits world displacement, hit pause, effects and collision.
