# Ludwig von Mises · The Seminar

Ludwig has found an error in your argument. He raises an index finger, consults *Human Action* and applies the whole book at once. He takes this very seriously.

[Play the scoped L5 build](../artifacts/mises/seminar/L5/MISES-L5-SRAM32.z64) · [Scrub every action](../artifacts/mises/seminar/L5/index.html) · [Watch the short reel](../artifacts/mises/seminar/L5/seminar.gif) · [Compare R48](../artifacts/mises/seminar/L5/comparison.png)

## First match

Cold boot with **8 MB RDRAM** and a separate **SRAM32** save. Pick **Mises** in the single bonus slot **0x4D**. Keep R48 and its SRAM96 save separate. The scoped ROM and the previews live in the local artifacts folder.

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

Put a second player on DK on Dream Land and swap ports. Compare a whiff with a real hit, try shielding between the three installments, land during the dive and recover from below the ledge. Try mirror picks in [different jackets](../artifacts/mises/seminar/L5/jackets.png). Listen for the call, check both result poses, then rematch. **Project64 and hardware gameplay are open.** Watch for excessive knockback, a missing follow-up at ordinary range, a bad landing or a frozen hold.

## Source and direction

The [matched package](../extra_characters/_MisesSeminar/Mises/) adapts the supplied first edition. It keeps its body, hand-bound book, 26-joint armature, profile and seven original source actions. The new edition gives him a wider stance, expressive eyebrows, white moustache and hair, a waistcoat chain, pocket square, red tie, cuffs, dress shoes, a raised finger and a gilt monogram. The right hand lectures and grabs. The left keeps the book. The close-range moves reward committing to an argument. Overextend and the book takes a while to put away.

The new 69 editable actions and their bindings include both forms of all three specials, the post-launch fall and landing, locomotion, 22 attacks including angles, five aerial landings, grab and pull, both throws, taunt, entrance, two selection actions, three wins and a loss. Two reluctant claps end in a facepalm. Menu, movement and combat share the same model. The four jackets use immutable per-actor display lists. Common system reactions and handling still use the underlying Falcon-compatible runtime. The sound effects comprise an original book impact, in-game cues and a cut of existing announcer phonemes. No historical voice recording is used.

## What was checked

L5 is 65,536,000 bytes. SHA-256 `7f966c12f2d680f9d9d0a0910645e3d41deb0df6b05a7b29715eeaa56ff45e33`. The local [build receipt](../artifacts/mises/seminar/L5/build.json) records all 94 input hashes.

- The Blender scene reopened and re-exported the model and 69 clips byte for byte. All 76 compiled animation routes, including aliases, matched the package. The boot audit, native memory scan, portrait and DK selection in both port orders passed. Eight costume switches in a two-actor fixture kept the actors independent.
- The compiled command tables contain [29 hit windows](../artifacts/mises/seminar/L5/contacts.json) across 26 scripts. The book arm's outermost vertex is 115.14 model units or less from the updated center inside a 139-unit radius. The compiled callbacks passed the air stall and single drop, launch, jump consumption, landing, stale callback and helpless-fall checks.
- L4's release test exposed a throw clock mismatch. L5 keeps forward throw active for 36 ticks and back throw for 40. The releases remain at 16 and 18. [Release and re-grab](../artifacts/mises/seminar/L5/release.json) and [paired attachment](../artifacts/mises/seminar/L5/paired.json) cover both directions and both facings. The [two-body preview](../artifacts/mises/seminar/L5/pair.png) samples the compiled held poses through release. Victim flight and live control remain open.

### Motion review

Reviewed selected frames for **69 of 69** new actions across the successive passes. L4 and L5 share 66 clip hashes. Both throws and the loss were reviewed again for L5. The [timed sample](../artifacts/mises/seminar/L5/seminar.gif) shows ten actions at nominal speed with every second tick rendered. The [72 endpoint comparisons](../artifacts/mises/seminar/L5/seams.json) include the 11 loops. Maximum joint-position difference was under 0.5 model units. The viewer tested every clip's first and last frames and stepping back. These are offline samples. Full continuous motion review in a match, hit pause, hearing the call in context, balance and selection through rematch are unverified.

| Group | Offline verdict and evidence | Remaining check |
| --- | --- | --- |
| Movement and special fall | Acceptable offline. The [walk and run](../artifacts/mises/seminar/L5/Steps.png) keep the book high while the free arm pumps. The desperate overhead canopy distinguishes helpless fall. | Feet at actual stage speed, turn exit and landing before the pose finishes. |
| Specials | Acceptable offline. The [three stages of B](../artifacts/mises/seminar/L5/Seminar.png) escalate from a point to a swing. The downward impact has a visible pause above his head. | Does the second strike connect against short fighters? Can a second player escape? |
| Ground and air | Acceptable offline. The [smash](../artifacts/mises/seminar/L5/Ground.png) now follows through low. The [stamp and split kick](../artifacts/mises/seminar/L5/Air.png) change shape on the way down. | Judge the fastest swings, angled coverage and late aerial landings on a real target. |
| Presentation and throws | Acceptable offline for solo acting. [Claps, slump and hand to forehead](../artifacts/mises/seminar/L5/Finals.png) replace an earlier loss that hid his face. | The two books overlap in the mirror grab projection. Check depth, live release, real result framing and announcer clarity. |
| Inherited shield, dodge, hurt, knockdown, ledge, item and rebirth actions | Unreviewed in L5. | Look for book clipping in the common poses. |

## Build and maintenance

The edition stays under an underscore folder so automatic roster builds continue to use the old package. Keep the scene, profile, binding map, matched resources and runtime together. The older signature pipeline targets the old Mises. The [scripts](../scripts/mises/seminar/) use the locked project environment, the local supplied game files, Blender 5.2 and Node. Use an unused version directory for a new build. Run one job at a time.

```powershell
.venv/Scripts/python.exe scripts/heavy_resource.py --task "Mises checkpoint L6" -- .venv/Scripts/python.exe -B -u scripts/mises/seminar/replay.py L6
.venv/Scripts/python.exe scripts/heavy_resource.py --task "Mises playback L6" -- .venv/Scripts/python.exe -B -u scripts/mises/seminar/viewer.py L6
```

`replay.py` stages an isolated copy, reopens the saved scene, verifies its exports byte for byte, builds and checks the ROM. For a fresh procedural edition, first initialize the workspace with `stage.py stage L7`, then run `candidate.py L7` under the same wrapper. The procedural route starts from the first edition. Preserve manual Blender edits through the saved scene route. The local viewer uses the packed geometry and decoded body tracks. It omits world displacement, hit pause, effects and collision.
