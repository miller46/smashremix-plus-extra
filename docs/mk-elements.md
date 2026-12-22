# N55 | Scorpion and Sub-Zero specials

[Play the pair](../artifacts/n55/MK-ELEMENTS-20261220-SRAM32.z64) · [Side-by-side motion](../artifacts/n55/view/attacks.gif) · [Key frames](../artifacts/n55/view/paired.png) · [Compiled checks](../artifacts/n55/Pair/elements.json)

Use 32 KB SRAM and a separate save from R42. Pick Scorpion **0x4D** and Sub-Zero **0x4E**. This build uses the N54 pair, canonical input delay and the original Freeze import. SHA-256 `758416cba27e88184e3c389fbd345e82c37cf89731637a90f2f74d75d80a62fd`.

## First match

1. As Scorpion, land a spear from close range and again from near its limit. Have P2 tap jump repeatedly and have P1 jab as control returns. Try a shield, then a third-party interruption if available. Check whether the opponent stays on the correct side and whether a second spear can loop.
2. Try fire breath just outside its previous range. Aim Up B diagonally past the other fighter, then try a wall and a low landing. Check reappearance, punch contact and control after landing.
3. Swap fighters. Shoot ice from the ground and during a jump. Watch where it leaves the hands, mash out and test a shield. Try sliding from farther away and punish a miss. Walk off a platform during the slide.
4. Let Sub-Zero drop below the ledge before pressing Up B. Check the rising fist and the ice burst at takeoff, ledge catch, fall and landing. Repeat facing away. Retest Scorpion’s forward and back throws, including after a missed grab. The earlier throw crash remains open for a live match.

## What changed

| Move | N55 behavior | What to watch |
| --- | --- | --- |
| Scorpion B | The 5% spear uses flat base knockback of 48 with no growth. Reel speed rises from 95 to 130. It slows to leave 160 units of horizontal space when closing from outside. | A close arrival while the exact hit is still active extends existing damage stun once to cover the remaining animation plus 12 ticks. Misses, blocks, timeouts and lost targets get no extension. |
| Scorpion Down B | Three flame bursts still start on ticks 12, 18 and 24. Horizontal speed rises from 24 to 36, with the same lifetime and radius. | The projected flames separate slightly farther while crossing the ground. |
| Scorpion Up B | A tucked knee on reappearance leads into a rising 9% punch, active on ticks 28–31. Fist radius rises from 34 to 52. | The same directional travel remains. Early landings now initialize the native landing interrupt flag. |
| Sub-Zero B | A low gather and two-hand thrust launch the larger, faceted ice ball on tick 14. It deals 8% and uses native freeze behavior. | The bright core carries contact. The trailing shards are decorative. |
| Sub-Zero Down B | Ground slide starts at 84 speed. The low boot stays active on ticks 6–20 with a 62-unit radius. The move still ends on tick 40. | Normal friction and edge departure remain. Air Down B still misses. |
| Sub-Zero Up B | Air startup arrests the initial descent. The knee drives up as a 9% fist rises on ticks 6–16. Launch velocity is 16 across and 90 up. | Ice spikes at takeoff collapse after 16 updates. They have no attack and the rise still fires if the effect cannot allocate. Only neutral B freezes. |

## Evidence and limits

Offline measurements use compiled fighter callbacks. Positions below sum native velocities on a flat floor or in open air, starting with no sideways input. The falling test starts at −42 vertical speed. All distances are world units. These do not include limb reach.

| Measurement | N54 | N55 |
| --- | ---: | ---: |
| Sub-Zero slide travel | 102 | 448.8 |
| Sub-Zero rise from ground | 499.8 | 1,146.6 |
| Sub-Zero rise during a fall | 238.8 | 1,095.6 |
| Flame travel after eleven updates | 264 | 396 |

The spear fixture starts in a valid damage state and advances horizontal damage velocity, the damage timer and the casting clock. Both directions and five distances from 100 to 1,900 left the intended 12 ticks. It also checks hitlag, lost targets, changed hit attribution, shields and interruption. A real opponent can move, land or collide with terrain differently. This test does not establish a guaranteed combo.

The compiled checks cover all twelve ground and air entry points, move scripts, launch timing, weapon creation and lifetime, jump use, melee windows, freeze and thaw, visibility restoration and landing. Native weapon construction read the two relocated displays separately. Resource allocation, graphics, sound submission, terrain queries and some status services use test boundaries. Both fighters passed the 99-fighter memory scan. Each passed 234 grounded limb samples, 186 aerial samples, 100 landing scenarios and 12 held jab transitions. Re-exporting Sub-Zero regenerated 62 files and matched the 106-file package. All seven revised clips matched a second export from the saved scenes.

### Motion review

[Scorpion](../artifacts/n55/view/Scorpion.png) · [Sub-Zero](../artifacts/n55/view/SubZero.png) · [Angled views](../artifacts/n55/view/angle.png)

N54 and N55 use the same camera within each comparison. The cast now pushes forward through both arms. The slide has a bracing rear hand and a long lead heel, and the rising knee separates the uppercut from a standing reach. Scorpion coils into the exit punch instead of appearing already extended. The short hand acceleration into the shot and exit punch is deliberate. The slide travels far enough that its safety on a miss needs attention.

The GIF samples packed ground motion at 30 Hz. Projectile and spike images are offline projections. Slide and ice uppercut travel use the measured paths. The teleport comparison isolates the exit. Air cast, rise and both teleport exits were also inspected as poses. Spear interactions with moving opponents, reflected ice visuals, audio mix and full landing transitions still need live review. No emulator or hardware result is claimed.

### Reproduction

Start from `codex/mk-ring` in the N54 workspace. The matched N55 packages live on `codex/mk-elements` and under `artifacts/n55/workspace/extra_characters`. Preserve the separate installed fighter sets. In `scripts/ninja_rebuild`, `element_author.py` exports the two scenes, `element_package.py` checks the repeat and applies `element_runtime.py` and `frost_mesh.py`. Use `element_checks.py` with the element, ring and flow arguments after assembly. Then run `element_review.py` against the matching ROM receipt. Use the shared heavy-resource lease throughout.
