# Dennis Rodman · P8b

[Play P8b](../artifacts/rodman/foundation/P8b/RODMAN-P8b-SRAM32.z64) · [Courtside player](../artifacts/rodman/foundation/P8b/index.html) · [Motion reel](../artifacts/rodman/foundation/P8b/court.gif) · [Earlier P5](rodman-rebound.md) · [Saved source](../extra_characters/_RodmanFinal/README.md)

**One slot.** Jack kept the rebound. A clean slam sends the ball down for 12%. A missed slam that meets a flat floor descending gives both players one chance to contest a 4% rebound. A second touch ends it. The move grants no extra jump. The pass, dunk, box-out, jabs, low guard, walks, selection and helpless fall keep their P5 clips. All 21 compare byte for byte.

## First game

Use a cold boot with 8 MB and fresh SRAM32. Choose the only bonus character, **Rodman 0x4D**. Try Dream Land first. Keep the daily R48 save separate.

1. Start against Kirby. Run, reverse, jump twice and land. Try the strip at three heights, up tilt and up smash from touching distance. Check the first step after each move.
2. Grab facing both ways. Hold until the opponent is steady, throw forward, then repeat backward near the edge. Watch for the first controlled jump after release. Check ledge catch into climb, jump and attack.
3. Switch to Fox. Pass into a shield and a reflector. Compare a direct Up B with a deliberate floor miss beside a platform. Swat at the bounce. If missing is consistently stronger, revisit the 4% follow-up.
4. Pick red and green Rodmans. Check both colors in select, the HUD, the entrance and after losing a stock. Throw out two balls together. Listen for the name on select and win. Taunt, play through a loss, then rematch.

## How to play him

| Input | Read | First active tick | Damage |
| --- | --- | --- | --- |
| Forward tilt | Reach across the body and strip high, straight or low | 7 | 8% |
| Up tilt | One-handed rising tap | 6 | 7% |
| Down tilt | Low lead sneaker | 6 | 6% |
| Dash A | Shoulder through a gap | 8 | 10% |
| Forward smash | Two-hand shove from the chest | 14 | 15% |
| Up smash | Two hands up through the rebound | 12 | 14% |
| Down smash | Low sweep in front, then back | 12 and 23 | 11% and 12% |
| Neutral air | Spread elbows, clear space | 5 | 7% |
| Forward air | Swat down across the body | 10 | 12% |
| Back air | Reach back to deny the shot | 7 | 11% |
| Up air | Tip the ball overhead | 6 | 9% |
| Down air | A tucked knee and a driving foot | 11 | 12% |
| Grab, forward or back | Pull to the chest, push away or sling around the hip | 7, release on 16 or 18 | 8% or 9% |

These are unscaled command values. Each aerial has its own landing and early and late autocancel windows. Game physics, attack scaling and hitstop still apply.

## Review record

[Stride](../artifacts/rodman/foundation/P8b/stride.png) · [Jumps](../artifacts/rodman/foundation/P8b/flight.png) · [Tilts](../artifacts/rodman/foundation/P8b/strips.png) · [Power](../artifacts/rodman/foundation/P8b/paint.png) · [Air](../artifacts/rodman/foundation/P8b/air.png) · [Landings](../artifacts/rodman/foundation/P8b/knees.png) · [Throws](../artifacts/rodman/foundation/P8b/pair.png) · [Edge](../artifacts/rodman/foundation/P8b/edge.png) · [Damage](../artifacts/rodman/foundation/P8b/hits.png) · [Entrance and taunt](../artifacts/rodman/foundation/P8b/show.png) · [Results](../artifacts/rodman/foundation/P8b/results.png)

- P6's first stride extended the lead arm like a punch. P7 shortened the swing and changed the driving knee between jumps. The higher, hands-out fall is easier to distinguish from the tucked Up B recovery.
- P7's two-hand push and overhead catch read well at distance. The first dash attack drove a shoe into the floor. The next pass solved for the tilted shoe sole after pose blending. It also brought the grab down and started both upward attacks lower.
- The one-knee takeoff and two-hand contest make the basketball role readable before a ball appears. At a side angle the forward smash hands nearly overlap. The taunt reads as waving for more noise, and the arms-wide celebration reads better at distance than the smaller shirt and hair gestures. The loss is intentionally restrained. In the two-body study the silhouettes overlap as the back throw crosses the hip, then separate at release.

[Six palettes](../artifacts/rodman/foundation/P8b/roster.png) · [Name call](../artifacts/rodman/foundation/P8b/announcer.wav) · [Shoe](../artifacts/rodman/foundation/P8b/squeak.wav) · [Impact](../artifacts/rodman/foundation/P8b/bounce.wav)

The six colors follow the supplied Hangtime head references 2, 6, 1, 8, 5 and 7. Green stays first. The name call edits the local roster recordings of Roy, Dr. Mario, Ganondorf and Bomberman. The squeak and hollow impact are original sound effects. Donor voice clips and crowd chanting stay muted. No Jam alternate, fire mechanic or second fighter slot was added.

## Evidence and limits

- [ROM and SHA-256](../artifacts/rodman/foundation/P8b/build.json) · [Boot prerequisites](../artifacts/rodman/foundation/P8b/boot.json) · [150-input replay](../artifacts/rodman/foundation/P8b/reopen.json) · [Motion banks](../artifacts/rodman/foundation/P8b/heap.json). The largest bank uses 12,720 bytes. Both preview load orders with DK retained 107,216 bytes free in Rodman's slot. Movement and weight match P5.
- [95 routes, 80 clips](../artifacts/rodman/foundation/P8b/checks.json). 64 pose boundaries matched exactly. Six had packing differences under 0.082 game units. A scripted player check sampled every selector at the beginning, middle and end. The comparison player includes 50 inherited P5 clips and the 21 earlier custom bindings. Review covered the linked motion sheets and selected transitions, not every frame in every camera.
- [Compiled commands and palette checks](../artifacts/rodman/foundation/P8b/court-tests.json). Fourteen two-port switches, six stock palettes, hitbox clocks and aerial landing windows. The name uses the same announcer ID on select and win. All three samples were found in the ROM. [19 basketball tests](../artifacts/rodman/foundation/P8b/basketball.log) include two active balls, reflection, floor, corner and cleanup cases.
- [Hand attachment and release](../artifacts/rodman/foundation/P8b/wrist.json). Both directions released once in each facing and accepted another grab. [Four-player Dream Land logic](../artifacts/rodman/foundation/P8b/scrimmage-8/result.json) then covered catch, pull, hold and forward release against Kirby, with Mario and another Kirby present. It stops at the first clean release. Graphics, hardware input and sound playback are excluded.

The viewer shows decoded in-place motion. The hidden stage movement tracks are excluded from both sides. The throw study uses the compiled wrist attachment and samples the partner's capture pose once per tick. It stops at release. Engine-driven climbs, ledge attacks, rolls, item handling, tumble and other inherited actions outside the binding list have no new acting pass. The syllable splice is audible on the short name call. The scope remains one bonus fighter. Project64, physical N64, full-roster integration, live sound mix, real two-controller play and rematch behavior remain unverified.
