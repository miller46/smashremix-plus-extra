# Cú Chulainn R19 · The three specials

Play **EXTRA29-20261216R19-CU-SPECIALS-SRAM96.z64**. Pick Cú at **0x54**. Bomberman stays at **0x4F**. The full build uses the banked SRAM96 profile. Keep R18 available for a direct comparison.

[ROM pose sheet](../artifacts/cu-r19/review/R19-Specials.png) · [Half-speed motion](../artifacts/cu-r19/review/R19-Motion.gif) · [R18 body](cu-ulster-r18.md)

## Try it with a second player

Use a flat stage, then one with a low platform and a ledge. Start with a short opponent. Repeat on a large one. Record the actual stage, platform, player count and opponent alongside the result.

- [ ] **Neutral B.** Tap from just outside grab range. Move out until the quick thrust misses. Hold B through the spark at the tip and release at the same distance. Compare the shaft and the point. Release before the cue and try landing during a charge. Check both directions and punish a miss.
- [ ] **Up B.** Start on the floor under a platform, then fall below the edge and try the same input. Check for a low sweep, a single clear rise, ledge catch and a vulnerable landing. Repeat when facing away. Try interrupting startup and the rise itself. Check how soon you can move after touching down.
- [ ] **Down B.** Start on level ground in each direction, ride toward a wall and off a short platform, then try it in midair. Watch for the harnesses, moving wheels, boot contact and clean removal of the horses. Hit Cú out of the ride. Check that normal reach and vulnerability return.
- [ ] **Next stock.** Try a hurley tilt after each move. Verify normal guard, spear, shield and controls after a KO and a Tag Team switch.

## Design and timings

| Input | Motion and reward | Commitment |
| --- | --- | --- |
| B | Six ticks to draw back. The quick thrust hits on release ticks 4–6 for 12% at the point and 7% on the shaft. | 20-tick release. |
| Hold B | Hold for 30 ticks after the draw. A tip spark and sound mark the threshold. Release for 16% at the point and 8% on the shaft on release ticks 6–10. | 30-tick release. No charge storage. |
| Up B | Gather, launch on tick 5, then sweep from low in front to overhead on ticks 6–15. Base damage is 13% at the point and 9% closer in. | Commits jumps. Native air drift resumes at tick 20. Special fall follows tick 36 if still airborne. |
| Down B | The grounded ride retains the 20/36/24 startup, run and dismount durations, with the existing terrain checks. | An airborne start keeps the short failed mount. |

The neutral move replaces the R18 throw. The stronger strike advances the leading foot and turns the shoulder through the extension. You can keep holding after the charge cue. The initial aim and timing are a balance pass for testing. Damage above is before gameplay modifiers.

The old R18 ground and air Up B tables pointed to a sword move. Jack reported no usable recovery. R19 uses dedicated spear motion and physics, stops a fall during the gather, transitions to air before applying lift and keeps the held spear visible. The root cause of the R18 experience remains unconfirmed.

The chariot uses both existing Quaternius Run sources and the Lotnik cart geometry. The finish adds distinct grey and blue-black coats, colored traces, browbands, eyes, manes, harness fittings and highlighted wheels. The team is staggered for the side view. The exporter fits body coverage and the temporary hurt volume to the new surfaces. R19 keeps the R18 body, UI, lance, twelve existing motion packets including the guard, and all 199 Bomberman animations.

## Review and limits

The offline review covers the draw, hold, both releases, ascent from the ground and air, and the gallop at the same scale as R18. The coil and shoulder drive separate the quick and committed variants. At side view the horses overlap, particularly at the heads, but the legs, light rim and contrasting tack now separate the team. The three-phase gallop still has a stepped cadence. The GIF fixes the actor origin to show posture. Stage travel, effects, audio, collisions and controller feel require a live match.

No new visual pass was made on locomotion, ordinary A attacks, the transition into special fall or landing, grabs, throws, damage, entry or results. Live platform height, ledge behavior, actual hit feel, sound balance, multiplayer performance and transitions between inherited motion and the new kit remain open for Jack.

## Build evidence

- Full ROM SHA-256 `2ef4aee371999c3ce9aa09470901e79972d7c36ed6ce126b891ae109202bdfa5`. Scoped ROM SHA-256 `8c17348484d5722144fcc27a16c138164f5e1dfb3e7642b0642b7105a4a12ccf`.
- R18 checkpoint `11bd1df0` supplies the actor and roster. The R19 scene holds ten new Actions. The character file is 254,352 bytes before HUD data. Its unchanged 4,302-triangle warrior with shield and spear shares the package with alternate displays. The compiled package has 22 active motion files.
- Eleven special checks on each build cover ground and air dispatch, release timing, both facings, hit geometry, display restoration, single launch, landing, floor limits, wall stops, interruption and loss of ground. The MIPS fixture explicitly models status loading and stage services. It does not simulate a complete match.
- Grounded tip reach in the decoded rig grows from 677 to 777 native units. The upward tip travels from 339 to 1,152 native units above the actor origin during contact, before stage movement. The launch callback contributes 960 units of upward travel before drift under unobstructed unit-speed integration.
- All 8,357 resources are accounted for against R18. Ten motions replace four, moving later IDs by six. The 47 changed dependency lists follow that mapping. Only Cú's mesh and its stock palette pointer changed among previously named resources. Checks include the roster boot prerequisites, 126-fighter motion allocation audit, 23 Bomberman callback tests, translation guard and 79 CSS, Tag Team and SRAM tests.
- Reports are in `artifacts/cu-r19/{scoped,candidate}`. The exact matched source is in `artifacts/cu-r19/workspace/extra_characters/CuChulainn` and the local checkpoint branch `codex/cu-chulainn-r19`. The shared checkout's experimental package is separate.

## Reproduction

Use the locked interpreter and the repository heavy-resource wrapper for every job, serially with two threads. Keep existing evidence and use a clean artifact destination. The R19 scripts under `scripts/cu_chulainn/r19` use the frozen R18 workspace and candidate plus the archived R17 Bomberman receipts. Run `stage.py`, `build.py scoped candidate` and `verify.py` from the checkpoint checkout. The stage script uses the saved R19 package directly.

For animation changes, open the R18 blend in background Blender and run `scripts/cu_chulainn/ulster_specials.py` with `-- artifacts/cu-r19/source`. Export its saved scene with `scripts/cu_chulainn/export_signatures.py` and `-- --donor-dir artifacts/cu-r18/v5 --finishing --bindings artifacts/cu-r19/source/bindings.json --output-dir artifacts/cu-r19/export`. The matched donor pair is the original unmodified profile input. The R19 package script installs the export and rebuilds the hurley display references before assembly. Keep the R19 ASM from the checkpoint together with those exports.

