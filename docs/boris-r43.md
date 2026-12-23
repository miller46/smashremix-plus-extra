# Boris · R43 · December 22

[Play R43](../Playtest/EXTRA29-20261222R43-BORIS-SRAM96.z64) · [Compare R42 and R43](../artifacts/boris-r43-dec22/view.html) · [Offline results](../artifacts/boris-r43-dec22/candidate/qualification.json)

Boris is **0x50** on the 29-character expansion. Start with R42 saves and the same SRAM96 profile. The stand-alone ninja experiments through N56 remain separate. On EverDrive-64 PRO select **SRAM96** and **Start Game / STD**.

## What to look for

- Scroll between Boris, Gengar and Blitz. The label now uses the same type, left edge and two-pixel shadow. The lettering for single-player and boss screens is unchanged.
- Stand still for three seconds to catch the raised chin and chest. The original glasses sit slightly forward with wider rims. The ordinary walk, shot and taunt are unchanged.
- On Dream Land, run in both directions with the RCP90. The free elbow should swing clear while the gun stays in front. Reverse and stop to check the joins.
- Try a short hop, backward air jump, long drop and fast fall. The lead knee rises, feet separate and the knees absorb the landing. Speed, gravity and jump force are unchanged.
- Tap A at close range against Kirby and a taller opponent, then hold A. The three Slappers start higher and sweep down. The timing and damage are unchanged. The hand path affects contact, especially on short opponents. Down tilt keeps its low position. The kick study remains unbound.

## Evidence and limits

The full build passed 81 roster checks, 155 Boris checks, 4 new motion and label tests, and 22 inherited fighter checks. The walk and taunt suite used the full roster’s memory map. The other Boris tests ran on the isolated ROM. Each ROM’s taunt command matched its own sound allocation. File comparison covers all 82 Boris animation slots. Fifteen changed, including start and stop transitions, jumps, fall, landing and jabs. Also changed were the model and the character-select name bank. Every other file payload matched R42. Only Boris's texture changed in the name bank. The new lettering matches the shared generator in both ROMs. The full-roster save layout is unchanged.

Review used side and three-quarter Blender views plus decoded motion. The old run hid the gun hand against the shorts. R43 gives it visible clearance. The second pass raises the gun over the leading knee. The final frame of the fall reaches toward the floor, and both feet are grounded through the landing. The Slapper still finishes lower than it starts. The viewer uses source poses at binding timing. It does not simulate jump travel, dynamic camera angles, cancels, hits or opponents.

Project64 and hardware acceptance remain open. No new visual pass was made on unrelated specials, throws, damage, ledge or victory animations. The previously reported Boris throw crash, selection twist and facing, point-blank Up A and HUD emblem are separate open issues. Retain the R38 Castle watch.

## Source and reproducibility

The R42 source was verified against its archived package manifest before staging. The revision has new editable actions, a matched model, all slot exports and the original 26-joint skeleton. The prior recovery receipt remains with R42 and the archived parent. R43 uses the ordinary humanoid exporter with explicit new jab names. Do not apply the R42 receipt to the new scene.

Use branch `codex/boris-r43` or `artifacts/boris-r43-dec22/workspace` for the matched package. Keep other fighters on their own latest branches. The original script to regenerate the selection name uses `generate_css_nameplate` with the roster font. The regression test is `tests/test_boris_r43.py`.

Full ROM SHA-256 `0197b2648efa8959c5292410a918f5c7a5dd870b7a58d64fe42fa687c9454a0e`
