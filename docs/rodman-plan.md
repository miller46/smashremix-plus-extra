# Dennis Rodman • Keep the basketball, rebuild the stance

**P10 polish** · [Play the ROM](../artifacts/rodman/foundation/P10/RODMAN-P10-SRAM32.z64) · [Compare with P8b](../artifacts/rodman/foundation/P10/index.html) · [Review and test coverage](rodman-polish.md). A larger ball, Down B slam, three-tap jab, distinct falls, roster lettering and the original game recording are ready for a match.

**Phase 3 through presentation** · [Play Rodman P8b](../artifacts/rodman/foundation/P8b/RODMAN-P8b-SRAM32.z64) · [Compare P5 and P8b](../artifacts/rodman/foundation/P8b/index.html) · [Moves, review and tests](rodman-court.md). Jack kept the rebound. The scoped build is ready for two-player testing.

**Phase 2** · [Rodman P5](rodman-rebound.md) · [Compare the pass and dunk](../artifacts/rodman/foundation/P5/index.html). Try the one-bounce rule in a match before adopting it.

**December 25 update** · [Phase 1 build and findings](rodman-foundation.md) · [Play P3](../artifacts/rodman/foundation/P3/RODMAN-P3-SRAM32.z64) · [Compare with R48 and the earlier guard](../artifacts/rodman/foundation/P3/index.html). The assessment below records the starting point.

[Compare the saved poses](../artifacts/rodman/plan-r46/index.html) · [R46 baseline](../Playtest/EXTRA34-20261224R46-STABILITY-SRAM96.z64) · [Source art](../artifacts/rodman/source-visual-20261127/decoded/hangtime-visual-reference.png)

**My pick is one roster slot.** Pursue the green-haired, white-and-red Chicago look from Jack's Hangtime reference first. Keep R46 intact. Try a punchier Jam-inspired alternate on the same fighter once the proportions work. A second slot earns its place if the two versions play differently enough that a friend would pick one for the moves alone.

The useful test is whether you can recognize a relentless rebounder before a ball appears. The reference itself has an upright standing row that resembles the current idle. **Use the defensive row as the target for play.** Save the tall, nonchalant pose for a moment when he's showing off.

## What we have

**R46, bonus 30, ID 0x65** is the comparison build. Jack's exact last test is unknown. I checked the [build record](../artifacts/stability-r46/candidate/build.json), [bonus order](../artifacts/stability-r46/candidate/portraits.json) and [source hashes](../artifacts/stability-r46/candidate/sources.json). All 63 Rodman inputs match the current package and November's revised visual export. The [earlier red prototype](../artifacts/rodman/preview/first-pass.png) predates that export.

**December 24 readback.** The Playtest ROM and symbols matched the build hashes. The ROM contained all 12 matching custom clips, plus the staged main, character and basketball resources. Rodman and Mario shared portrait offset `0x1078`. The four reviewed sequences matched the model and clip hashes. The private study retained the same model, ball and 12 original clips.

| Area | Findings and judgment |
| --- | --- |
| Model | A custom basketball body on Captain Falcon's 26-joint rig. The green hair and white kit with a broad red stripe are instantly legible. The high square shoulders, nearly straight limbs, narrow wrists and tiny dark toes lose the softness of the photographed athlete. The [hand geometry](../scripts/rodman/author_visual_study.py) is a tapered extension with the forearm texture. A palm and thumb silhouette would help sell both defense and ball handling. |
| Movement | [Idle](../artifacts/rodman/visual-correction-20261128/source-v9/packed-idle-v1/idle-three-quarter-000.png) hangs both hands at the thighs. Midway through the loop the legs still look locked. He has a distinct helpless fall and special landing. Most ordinary movement, including the regular fall, still comes from Falcon. |
| Specials | [Neutral B](../artifacts/rodman/visual-correction-20261128/source-v9/encoded-full-v1/rodman_pass_ground-native-three-quarter-RAW.png) launches a real ball. The gather looks one-sided for a chest pass. [Up B](../artifacts/rodman/visual-correction-20261128/source-v9/encoded-full-v1/rodman_dunk_ground-native-three-quarter-RAW.png) launches at tick 7. The arm peaks around 14, then folds before the ball releases downward at 20. The pose undersells the slam. Down B is a short box-out. The ball expires on stage contact. Rebounding is still an opportunity. |
| Combat | The [installed bindings](../extra_characters/Rodman/animation_sources.json) include three jabs, six special variants, idle, helpless fall and special landing. That accounts for all 12 custom clips. The ground attacks beyond the jab, aerials, grabs and throws still need individual review and basketball-specific work. The first-pass README is out of date on Down B and jabs. |
| Presentation | The [R46 roster](stability-r46.md) carries forward the [Mario portrait fallback](roster-r45.md#limits). The name is set. Six configured costume slots and eight reference hair colors do not establish six distinct in-game looks. Actor and crowd calls are muted. Selection acting, entrance, taunt, results, HUD, stocks and announcer need a review together. |

**Useful work off to the side.** The [December study](rodman-source33-native-floor-20261211.md) has 20 clips including crouch entry, hold and rise, three forward tilt heights, up tilt and down tilt. The same body gets lower, but the [front guard](../artifacts/rodman/defensive-crouch-source33-v7/full-movies-v1/packed-front/crouch_wait-0009.png) has high elbows and the [side guard](../artifacts/rodman/defensive-crouch-source33-v7/full-movies-v1/packed-side/crouch_wait-0009.png) stacks the legs. Preserve the editable work. It passed the bounded compiled check. The complete 1,735-case check and adoption remain open. Revisit the guard before investing in that run.

## What “use Hangtime directly” means

The N64 port presents players as [2D bitmaps](https://www.world-of-nintendo.com/reviews/nintendo_64/nba_hangtime_carlson.shtml). Our [source inventory](rodman-source-scout.md) found separate photographed heads and bodies. The [238 body frames in two uniforms](rodman-visual-correction.md) and head views came from the archived **arcade** source. The local N64 cartridge image matches the recorded hash. Its player art has not been decoded or compared frame for frame. The Jam resemblance is a style judgment. I found no SNES art in the documented inputs.

| Direction | What it buys us | Decision |
| --- | --- | --- |
| Hangtime-inspired 3D | Athletic silhouette, photographed color and shading, readable hands and shoes across turns, throws and result cameras. | First choice. Refit the visible body and test the existing rig under load. Keep the ball system, bindings and existing package as the control. |
| Jam-inspired alternate | Stronger contrast, larger head read and bold uniform blocks. A black-and-silver Spurs option would nod to the [SNES Tournament Edition pairing](https://www.world-of-nintendo.com/manuals/super_nes/nba_jam_tournament_edit.shtml). | Optional comparison. Start with a palette study. A different head size or outline needs geometry support, so test that separately from colors. |
| Literal N64 sprites | Closest possible source look at the matching camera angle. Rotations, depth, grabs, missing fighting poses and both facings would require a separate solution. | Only pursue for a deliberate flat-sprite fighter. First compare supplied N64 views against the archive. A whole second fighter is too early. |

## First decision and follow-through

1. **Prove the silhouette.** Compare R46, the defensive study and a revised stance at the same camera, scale and facing. Show the front, profile, selection and match idle. Look for a natural shoulder slope, readable hands, broader white shoes, relaxed knees, staggered feet and eyes on the opponent. Check the silhouette again with hair color hidden. If the new stance alone fixes a problem, leave the underlying rig alone. If the fault persists across rest and bent poses, correct the fit before replacing clips.
2. **First playable checkpoint.** One scoped fighter. Check select, spawn, idle, first step, stop, reversal, held crouch and rise. Use a distinct portrait so P2 can find him. Preserve the three specials and jab chain. Compare against R46 at match distance and check both sides. Stop expanding the move list if the basic body still reads as a mannequin.
3. **Make the rebound matter.** Keep the pass, rising dunk and box-out. Try one bounce on a missed dunk. Let the attacker fight for a second touch and P2 swat it away. No extra recovery jump. Drop the idea if it rewards missing more than landing the dunk. Test close passes, reflect, shield, two balls, interruption and cleanup. Judge the dunk by the hand, visible ball and actual downward release together. Keep an on-fire streak optional until the ball is fun without it.
4. **Finish in small groups.** Run and defensive changes of direction, jumps, ordinary and post-Up-B falls, then ground A, five aerials with landings, grabs and both throws, reactions and ledge play. Favor boxing out, swatting a shot and fighting for position. Reuse convincing parts of the private study after checking the new fit. Check each group through the first controllable input.
5. **Finish the personality.** Carry showmanship through hair colors, selection, entrance, taunt, sounds, victory and defeat. Check the portrait, name call, HUD and stock icons at actual size with P2 present. Replay a loss and rematch. Reassess a Jam alternate then. A separate aerial scorer is an option only if it plays distinctly from the defensive rebounder.

**Evidence boundary.** This is a planning review. I examined the archived reference, saved poses and frame sequences for four of the 12 installed clips (idle, grounded pass, grounded dunk and special landing), plus samples of the separate crouch and down tilt. All four installed clips need acting work. The other eight, inherited moves, full-speed transitions, world travel, collisions, audio and menu playback remain unreviewed here. No new build, Project64 result or N64 result.

**One match to judge R46.** Use a cold boot in Project64 with 8 MB RDRAM and a separate SRAM96 save. R46 exceeds the builder's 64 MiB console warning. Pick bonus 30 against Kirby on Dream Land. Stand still, reverse twice, then jump and fall without B. Does he already look like a defender? Pass from touching distance, box out, then dunk beside the platform. Watch when the hand lets go and whether the recovery feels different from an ordinary fall.
