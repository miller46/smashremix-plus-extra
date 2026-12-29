# Hulk · Avengers

**December 29 · [H05 scoped ROM](../../artifacts/hulk/H05/candidate/HULK-H05-SRAM32.z64) · [Play Thunderclap with sound](../../artifacts/hulk/H05/thunderclap.html) · [Compare H04](../../artifacts/hulk/H05/index.html#NSP_GROUND) · [Offline receipt](../../artifacts/hulk/H05/candidate/receipt.json)**

Hulk is the only extra, 0x4D. Cold boot with 8 MB RDRAM and a fresh SRAM32 save. Keep this save separate from the daily roster and other scoped ROMs. SHA256 `7437d0191b230321f5fe0ef6317a2f8f7396a4121957d1c44a3f42dc26bb4f90`.

**Tap B with the stick centered.** Hulk spreads his palms, grunts and claps them together. “THUNDERCLAP!” appears above him during the move. The spoken line is still missing. Sound blocked the voice clip. The new impact sound is a separate handclap.

Pick contrasting shorts. Confirm Hulk to see the chest beat. On Dream Land, have P2 shield the clap, then step in during recovery. Jump over the ground shock, take turns throwing each other, and use Up B just below a ledge. Rematch with the colors swapped. Listen for the name and check that neither player loses control after an interrupted move.

| Input | What to look for | Response |
| --- | --- | --- |
| Tap A twice | Low lead punch into a heavier cross, 4% and 7%. Second punch available from tick 12. | Back out after the first or block. Holding A has no rapid loop. |
| Tilt, dash, smash | Angled forward punches, a low sweep, an uppercut, running shoulder, cross, two-fist lift and front then rear down smash. | Duck under the high angle. The second down smash swing goes behind him. |
| A in air | Two-sided clothesline, forward hammer, rear strike, overhead lift or downward fists. | Change height and punish the deeper landing after down air. |
| B | Arms spread before Thunderclap. Active 16–20, 16% on the ground and 14% in air. | Shield or move behind him. He's committed for 44 ticks. |
| Up B | Rise on tick 5, punch through tick 18 and enter special fall. | Stay outside the fist and punish the descent. |
| Down B | Both hands overhead, then an 18% ground shock on both sides. In air he dives once and swings downward for 16%. | Jump clear of the low shock. Leave room for the fists. |
| Grab and stick forward or back | Catch on ticks 7–9. The lift releases forward on 16 for 8% or back on 18 for 9%. | Sidestep the reach or jump before the catch. |

## Thunderclap · H05

The two neutral B actions changed. The other 60 animation files match [H04](../../artifacts/hulk/H04/candidate/HULK-H04-SRAM32.z64). The open hands come from the same Avengers mesh, with their own Thunderclap shape key in the saved scene. The render routine switches the root lettering and both hand displays for each Hulk separately, with opposite lettering orientations for left and right.

The [ground](../../artifacts/hulk/H05/candidate/NSP_GROUND.json) and [air](../../artifacts/hulk/H05/candidate/NSP_AIR.json) scripts use the same markers. The grunt, hands and lettering start on tick 4. The handclap, flash, shake and hitboxes start on tick 16. The hands stay together through tick 20. The lettering clears and the fists return on tick 34. An interruption or landing also clears the effect. [Display and contact checks](../../artifacts/hulk/H05/candidate/thunderclap.json) cover two actors, both directions, interruption, landing and the gap between the closest vertices of the exported hands.

**Offline match.** In the [ground sequence](../../artifacts/hulk/H05/candidate/battle.json) Mario took 16% on contact. The engine requested one clap, even through nine extra frames of hit pause. Hulk returned to idle, took Up B, landed and returned to idle again. The other Hulk hit Kirby with Down B for 18%. After [two throws](../../artifacts/hulk/H05/candidate/throws.json), the two Hulks jumped and used [air B](../../artifacts/hulk/H05/candidate/air.json) together. Both were out of range. The 14% air value comes from the compiled hitboxes. The offline scheduler captures sound requests. It does not play the game mix.

**Motion review.** Compare the [ground](../../artifacts/hulk/H05/NSP_GROUND.png) and [air](../../artifacts/hulk/H05/NSP_AIR.png) samples with H04 at the same scale. The broad windup, open fingers, short contact hold and outward recoil read most clearly at three-quarter view. From directly beside Hulk the palms overlap, so the lettering and crack help sell the impact. The air pose keeps the knees tucked. H05 review focused on these two moves. The broader motion notes below cover H04.

For the live check, face each other with two Hulks and press B. Swap sides, jump, then tap B again. Check the lettering at match distance, whether the clap cuts through the hit sound and whether the fingers close after landing. Interrupt one player during the windup and check the other keeps his own callout. Project64 and N64 results are open.

## Source and rebuild

Jack supplied the Marvel Future Fight iOS Avengers OBJ. No prior Hulk delivery or move brief was found. Keep the scowl, enormous shoulders, bare feet and torn dark shorts. The separate scenery mesh and specular map stay with the local originals. The archive has no skeleton, motion or audio credit.

The archive came from Jack's Downloads folder. [Source hashes](source.json) cover the selected ZIP and its contents. No ripper is credited in the archive. The full mesh is fitted to the Base Human Captain-compatible rig, with closed joints, tucked fingers and a brighter diffuse map split into twelve RGBA16 tiles. The body uses 2,096 triangles. During Thunderclap the display adds two triangles for the lettering. [Source and fit](../../artifacts/hulk/H05/fit.png) · [Four costumes](../../artifacts/hulk/H05/lineup.png) · [Menu assets](../../artifacts/hulk/H05/menu.png)

Keep [hulk.blend](hulk.blend), the profile, bindings, animations, rules and sounds together. The model, keyframes, markers and packed images live in the scene. No extra music. OpenAI Sound supplied new synthetic speech for the name and monster sounds for exertion, hurt and the bellow. [Audio provenance](audio.json) records source hashes and cuts. I listened to the decoded 16 kHz cues in isolation. The announcer is short with a light accent. Actual mix and pronunciation on the select screen need a live check.

Use the locked environment from the repository root. Use a fresh version for each build. The export path reopens the scene and retains the current event tables. For H05 I used `clap` in place of `export` to rekey only the two neutral B actions, regenerate events and export the matched set. The authoring path `replaycombat` regenerates the keyed performances from [acting.py](../../scripts/hulk/acting.py) and [combat.py](../../scripts/hulk/combat.py) before exporting and is how H04 was made. Preserve hand edits before using it. The one-time seed importer expects the original ZIP and its extracted directory. It is unnecessary for ordinary builds.

```powershell
.venv/Scripts/python.exe -B -m unittest -v tests.test_hulk_package
.venv/Scripts/python.exe -B scripts/heavy_resource.py --task "Hulk replay" --timeout 7200 -- .venv/Scripts/python.exe -B -u scripts/hulk/candidate.py H06 export --throws --battle
```

The local Base Human tools use `scripts/ninja_gait_export.py`, `scripts/ninja_gait_pose.py` and `scripts/ninja_rebuild/raster.js`. Those files are present but untracked in this checkout. Keep them locally for Blender replay and previews. The compiled fighter package can be appended without them.

## Grip and close contact · H04

Hulk's coordinator owns [the tools](../../scripts/hulk), this matched scene, profile, bindings, exports and package. I reopened the saved rig and exported all 62 Actions without the motion cache. None match the original H01 clip bytes. Six clips changed after H03, covering grab, pull, both throws, neutral air and down smash. Confirm now plays the chest beat on menu action 4. The two wins, selection reprise and loss use the other results rows. The daily full roster stays separate.

| Review | What the evidence covers | Still to check |
| --- | --- | --- |
| [Movement](../../artifacts/hulk/H04/index.html#RUN) | Match and select idle, all walks, dash, run, stop, turns, crouch, front and back jumps, double jumps, falls and landings. The low hands leave the face visible. The sprint is more convincing than the slow walk, which is still fairly stiff. All 11 loops close. The [15 sampled transitions](../../artifacts/hulk/H04/continuity.json) differ by at most 0.3 world units at the joint centers. | Stick-dependent foot sliding, rapid reversals, platform drops, live facing switches and fast falls. The back double jump rotates around the inherited aerial root. |
| [Attacks and hit clocks](../../artifacts/hulk/H04/candidate/contacts.json) | Both jabs, all tilt heights and smash families, dash, five aerials and each landing. Strongest silhouettes are the long clap anticipation and two-hand slam. The horizontal air strikes read more alike than the upward and downward pair. All forward smash angles share the cross. Optional charge uses the existing game setting. | Uneven taps, hitstun escape, shield pressure, charge balance, rising and falling air hits, early, late and Z-cancel landings. |
| [Spacing](../../artifacts/hulk/H04/candidate/spacing.json) | Compared installed windows and packed motion with R53 idle hurt volumes for Kirby, Puff, Mario and DK. Both jabs, grab, the rear sweep and the corrected neutral air now overlap all four in their test regions. Negative gaps indicate overlap. Air tests allow best placement within a bounded region. | The high forward tilt passes over short opponents. Up tilt is close-range. Spacing estimates omit movement and do not establish a guaranteed hit or combo. |
| [Two-body study](../../artifacts/hulk/H04/grip.gif) and [match](../../artifacts/hulk/H04/candidate/throws.json) | The lift separates the torsos better than H03. Hands can still overlap the partner during the turn. The compiled fixture exercised both directions, both facings and three target scales over 306 samples. A separate Dream Land scene started two grabs and used stick input for the releases. Mario took 8% forward and Kirby took 9% back. Both Hulks released their targets and jumped. | Real pad grab startup, miss, timeout, mash escape, swapping roles, chain grabs and true mirror-match capture. The paired clip uses a reconstructed partner pose. |
| [Specials](../../artifacts/hulk/H04/candidate/specials.json) | Both facings and all six forms. The callback checks cover entry, interruption at tick 7, cleanup, leaving the floor, landing and expiration with engine calls bounded. The aerial smash has one downward velocity impulse. | Air-to-ground interruption during hitlag, ledge pickup, shielding, bypassing the slam, KO, respawn and rematch. |
| [Compatibility](../../artifacts/hulk/H04/reactions.html) | 120 clips decoded from 134 inspected routes. Sampled hurt, tech, ledge, KO, rebirth, defensive actions, throws and item use. Inherited rolls and ledge kicks still look like a lighter fighter. Item poses omit the item mesh. | The [inventory](../../artifacts/hulk/H04/candidate/inherited.json) lists 14 routes without a standalone reconstruction, including hold shield, shield stun, capture wait and heavy item hold. No complete live reaction, item or stock cycle was observed. |
| [Presentation](../../artifacts/hulk/H04/index.html#MENU_SELECTED) | Wait, confirm, arrival, challenge, wins and slumped defeat. The two raised-arm poses are similar at a distance. The alternate win has a ground strike first. Independent costume changes on two actor records passed eight checks, including fallback for an invalid slot. | Native menu lighting, nameplate layout, announcer and effects mix, changing color after backing out, interrupting taunt, results and reselect. |

The [second H04 Dream Land test](../../artifacts/hulk/H04/candidate/battle.json) used controller inputs on two Hulks. Thunderclap hit Mario for 16%, ground smash hit Kirby for 18% and Up B rose 1,569 units from rest. Hulk entered special fall, landed and returned to idle. No offstage ledge grab was simulated.

The [offline receipt](../../artifacts/hulk/H04/candidate/receipt.json) ties the ROM hash to the two scenes, three package tests, 76 routes, allocation checks, both viewers and the previews. An initial viewer-only run timed out. Caching the Math binding in the test harness allowed the retry to complete all 2,940 custom and 3,762 inherited playback ticks.

This is a sampled visual review supported by per-tick decoding and automated playback. The viewer can step and replay the clips at 60 ticks per second. It omits travel, the camera, sound, particle effects and engine blending. Full-speed artistic approval for every transition, Project64, and an N64 match remain open.

## Design decisions

One owner for the fitted mesh, Captain-compatible Base Human rig, Actions, rules and export. First check facial legibility and rigid joints on the native model in selection, stride and crouch. Then replace the inherited specials, A kit, movement, throws and acting. Keep the daily roster separate. Test mirror costumes and a rematch.

- Mass should show in a rolling stride, a planted shoulder drive and a deep exhale at rest.
- Impatience should show in the forward hunch, a sudden two-hand clap and a chest pound after selection.
- Reversible move choices are Thunderclap on B with a vulnerable draw back, a rising fist on Up B with a helpless descent, and a low two-sided smash on Down B that P2 can jump. No passive resource or side special.

## First fit · December 26

H01 was a private baseline, scoped 0x4D with fresh SRAM32. SHA256 `67c8c0ae1f825ecd36b2ca859924978a36e7b804afb4dc191c48a42b3f34942d`. The [fit sheet](../../artifacts/hulk/H01/fit.png) compares the source and both sides of the fitted rest pose. The [viewer](../../artifacts/hulk/H01/index.html) plays the 54 baseline Actions on the fitted body. The face and fabric read well, but the high guard masks the chin and the runner moves like a much lighter boxer. Specials and reaction motions here are inherited. No custom voice in H01.

The ROM passed offline boot checks, 68 route comparisons, native heap sizing, four hold inputs, four releases with repeat search and 102 attachment samples. No live results. Next lower the guard, swing the shoulders and give both players readable anticipation on all three specials. Preserve the face and the verified hold exits.

## Movement and B · H02

The [comparison](../../artifacts/hulk/H02/index.html) and [ground and air poses](../../artifacts/hulk/H02/specials.png) show the lower hands, shoulder swing and clear overhead windup. The dive needed an upward knee guide to keep the shin from lining up with the rig's bend guide. The leap carries one fist up, then both arms spread in special fall. The descent still needs a live ledge test. The A kit, grab and entrance are temporary here. The entrance ends too high and an early jump snaps out of the squat. Replace those clips and close up the raw transition gaps.

H02, scoped 0x4D SRAM32, SHA256 `8ad0f20e0594eadb78c8cb172573cc19275c586a5b9e47cc27faff531f73351f`. Boot, file comparisons, 76 bindings, hold and release, 12 special callback cases, 22 strike clocks and allocation passed. Old A hitboxes miss short targets in the [spacing study](../../artifacts/hulk/H02/candidate/spacing.json).

## Combat and performance · H03

H03, scoped 0x4D SRAM32, SHA256 `874bd926d4f89b9be8fa235772de26dd5aae08893bae448f43736525d74defa8`. [Compare with H01](../../artifacts/hulk/H03/index.html) or [inspect the two-body catch](../../artifacts/hulk/H03/grip.png). Four palette slots, 62 distinct Actions and 76 installed routes. Reviewed packed samples of all the custom families, plus 70 inherited motions including ledge options, shield entry and release, rolls, hurt, tumble, tech, stun, standups and rebirth. The scooping upward strikes and new low jabs pick up Kirby. The raw grab and throw handoffs line up, but the held fighter crowds Hulk's torso. Neutral air reaches too far to the sides of the combat plane. The CSS confirm table still points at the waiting motion. Fix those three issues together with the tight rear swing and grab contact. No Project64 or hardware observations.
