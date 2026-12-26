# R52 attack contact and Gengar · December 26

[Play the full roster](../Playtest/EXTRA35-20261226R52-CONTACT-SRAM96.z64) · [Filter the contact review](../artifacts/contact-r52-cpu/index.html) · [Compare Gengar](../artifacts/contact-r52-cpu/Gengar.html) · [Forward air](../artifacts/contact-r52-cpu/Gengar-air.png) · [Offline results](../artifacts/contact-r52-cpu/candidate/qualification.json) · [Project64 profile](../artifacts/contact-r52-cpu/candidate/Project64.rdb)

All 33 offline groups passed, including 81 regression tests. Gengar’s [two-punch replay](../artifacts/contact-r52-cpu/candidate/jab.json) reached 3% then 8% on both targets and returned both Gengars to idle at tick 27. R52 also passed [seven CPU replays](../artifacts/contact-r52-cpu/candidate/cpu.json). Project64 and N64 results on this build remain open.

SHA-256 `ce36e81d5e13ff1e84630f54c3ddebeed1783145a3ec330cd8831a940aa76c12`

## A short match to try

Cold boot with 8 MB RDRAM and back up your SRAM96 save. R52 keeps R50 and R51’s save layout, bonus order and 35 extra fighters. Use a fresh boot between versions. The 88.5 MiB image exceeds the builder’s 64 MiB console warning.

1. On Dream Land with items off, hover over Gengar (bonus 21), then fight Mario. Stand still for a full loop, drift forward, reverse out of a run and taunt. Look for the grin and raised paw, the lag in the feet and two quick laughs. Try the five lifts in succession and land on a platform.
2. Grab Mario from touching distance, hold him, then throw in both directions. Miss one grab. Try two punches and a low forward air, first close and then at the tip of the tongue. Try Down B and interrupt it. Check that the tongue disappears after each move. Repeat against Kirby, swap sides, lose a stock and rematch.
3. Try the short-target checks below. Do the first jab from rest, then hold A. Compare a standing opponent with a crouch, shield, a short hop or a step back. For up smash, check that it still catches an opponent jumping over the fighter’s head.

## CPU crash check

The [R51 crash](cpu-attack-crash-r51.md) came from the attack selector storing more than 20 weights for Ken or Ryu. The R52 builder checks the 24-slot repair after the character appender and installs it if needed. The first contact candidate `633dd28a` shared R51’s fault and stayed out of Playtest. This release keeps R51’s 35-fighter set. The separate Clippy integration is outside this comparison.

The [CPU check](../artifacts/contact-r52-cpu/candidate/cpu.json) read normal and level 10 behavior tables for all 132 IDs. The 66 distinct tables have at most 23 ground options and 18 air options. The seven offline tests used the captured match state with R52’s compiled tables and selector changes. The Ken case returned the intended Up B command. The widened Ryu case admitted all 23 options. These replays stop at command dispatch. Only the 25 instruction bytes and the checksum changed from the previous R52 candidate.

To retry the freeze, play Gym Leader Castle with level 10 CPU Sonic, Dragonite, Sub-Zero and Ken on ports 1–4. Let Ken fight Dragonite up close, finish the round and rematch with Ryu in port 4.

## Dream Land results

These are four-port offline runs of the compiled match routines, two pairs per scene. Both builds used the same opponents and setup. The first six attacks were repaired in [R49](contact-r49.md). All six already landed on R51, so I kept their contact paths and used them as controls. Damage is from a fresh target. A catch requires the attacker and victim to enter the linked grab state.

| Attack and opponent | R51 | R52 |
| --- | --- | --- |
| Sub-Zero jab vs Mario | 3% | 3% |
| Scorpion jab vs Kirby | 3% | 3% |
| Dr. Mundo jab vs Mario | 5% | 5% |
| Skellington jab vs Kirby | 3% | 3% |
| Boris up tilt and up smash vs Kirby | 11%, 18% | 11%, 18% |
| Core jab vs Mario | Miss | 3% |
| Tall and Stout jabs vs Kirby | Both missed | 3% each |
| Zangief jab vs Kirby | Miss | 4% |
| Mises jab vs Kirby | Miss | 3% |
| Blitz jab vs Kirby | 5% | 5% |
| Gengar grab vs Mario | Miss | Catch |
| Tall grab vs Kirby | Miss | Catch |
| Blitz and Mises up smashes vs Kirby | Both missed | 15%, 17% |
| Gengar forward air vs Mario and Kirby | Both missed | 16% each |

The 18 comparisons cover seven successful controls and eleven R51 misses across ten moves. Both forward airs started 86 units above the floor and 320 units from the opponent. Positions matched through the fourth update, when both R52 targets took damage. Hit pause and the initial update mean test ticks can differ from authored script ticks. [See the exact outcomes](../artifacts/contact-r52-cpu/candidate/contacts.json).

## What changed

- **Gengar** uses 21 revised clips on the supplied rig. The select and idle poses rise, turn the grin toward the camera and curl one paw. The three walks, dash, run, brake, turns, jump, fall, landing and five lifts carry that float into movement. Alternating shoulders lead the lifts. The taunt rises and shudders twice. The reach and pull bring the left paw across the center without hiding the face. Forward air now centers the two hits and the spark on the tongue. It keeps the original radii, script ticks 5–12, damage and launch settings. The shared command remains intact.
- **[Core](../artifacts/contact-r52-cpu/Core.png), [Tall](../artifacts/contact-r52-cpu/Tall.png) and [Stout](../artifacts/contact-r52-cpu/Stout.png)** lean into the reach, start the rising attacks lower and aim their hands and kicks for their own proportions. Added inner arm or leg coverage keeps a close target from standing between the body and the outer hit. The three sizes keep their individual source packages.
- **[Zangief](../artifacts/contact-r52-cpu/Zangief.png)** reaches more centrally on both punches, the up tilt and the forward kick. **[Mises](../artifacts/contact-r52-cpu/Mises.png)** opens lower and lifts through the target. **[Blitz](../artifacts/contact-r52-cpu/Blitz.png)** starts his up tilt and smash lower. His dash and three forward smash angles also have an inside hit closer to chest height. **Rodman** gets wider contact on the second jab and two smashes.

## Motion review

I reviewed the 21 changed Gengar clips side by side at matching scale, including the front and profile, and compared forward air at six active ticks. In the [motion samples](../artifacts/contact-r52-cpu/motion-range.json), vertical travel rises from 5 to 57 model units in idle, 4 to 45.75 during a run and 0 to 42.5 in the running turn. The grin and taunt read best. The banking is subtler in profile. Some poses still dip slightly below the model’s reference plane, especially in landing. Check the actual floor in play. Duration, root track and end poses stay fixed. The pull starts from the new reach. Movement speed, gravity and flight rules are unchanged.

The strike sheets compare the active joints at matched scale. Tall’s punch still takes a steep diagonal and Blitz’s second high contact needs a jumping target. I did not rewatch every fighter’s full moveset. Gengar’s damage reactions, teleport, other specials, victory and complete in-game joins remain outside this visual review.

## Reading the roster review

Of 1,245 measured action entries for 35 extras, 71 have changed contact paths or sizes in eight packages. Active tick sets matched between versions. A total of 27 entries were replaced by other actions at runtime. The review lists those base slots separately. It follows the compiled replacement table for ranking, including Meta Knight’s forward tilt, and checks the first swipe in his jab loop. Snake’s Nikita forward smash needs a projectile test.

Across 348 common ground attacks and grabs against 129 resting fighters, pairs with no close overlap dropped from 5,078 to 1,324 out of 44,892. No tested ground move’s count increased. Gengar’s grab went from 90 flagged opponents to one. The original six had zero flagged opponents on either version. Of the 175 standard aerials, Gengar’s forward air was the one that missed the sweep against both Mario and Kirby. All 175 now overlap both targets somewhere in the sampled range.

The [R51](../artifacts/contact-r52-cpu/r51/contact.csv) and [R52](../artifacts/contact-r52-cpu/r52/contact.csv) files include aliases, angled moves and character-specific action slots. The scan follows active commands on the compiled animation and skeleton, then compares the projected attack spheres in three dimensions with approximate resting hurt volumes. The five references are Kirby, Jigglypuff, Mario, Captain Falcon and Donkey Kong. Ground spacing uses the fighters’ combined push distance. Aerials sweep offsets in the intended direction. A move can reach somewhere in that sweep and still miss at a particular jump height.

**What the scan cannot settle.** Some high swings and second punches should pass over or beyond a stationary opponent. Blitz’s opening jab had a small modeled gap and dealt 5% in both match runs. The report lists ten partially timed entries and 41 more it could not resolve, including long scripts, loops, unsupported commands and Gengar’s four teleport transitions. It does not simulate shields, stage edges, all airborne hurt poses, projectile travel or every combination of players and inputs.

The three largest remaining counts all produced contact in [additional R52 match checks](../artifacts/contact-r52-cpu/follow.log). DK Ult’s second jab had 113 flagged opponents. After the first hit pushed Mario and Kirby away, a buffered follow-up took both from 4% to 10%. Achilles and Mises had 80 and 74 flags on grab. Both caught Mario. A count alone is a poor reason to enlarge a hitbox. Next check Rodman’s and Cú Chulainn’s up tilts and DK Ult’s up smash against short opponents, then try them as anti-airs.

The assembler repeated R51’s three warnings about missing grab or capture wait entries on Kazuya and Meta Knight. Those interactions still merit controller tests.

## Rebuild

Use a fresh `artifacts/contact-r52-cpu` directory. The overlay uses the pinned R50 Git inputs, the local USA cartridge, the R51 scripts and the locked environment. It stages the roster separately, then exports the matched changes before assembly. Active packages and source scenes stay in place. Comparison and qualification also need the R50 and R51 local releases, R51 workspace, previous test fixtures, Node and the local R51K image and guest snapshot described in the [CPU replay notes](cpu-attack-crash-r51.md). The optional whole-image comparison uses the superseded local candidate in `artifacts/contact-r52-final`. The reference step uses the stored R51 match logs when the ROM hash matches and can replay missing scenes.

```powershell
$python = '.venv/Scripts/python.exe'
& $python -B scripts/heavy_resource.py --task "R52 checks" --timeout 7200 -- $python -B -u scripts/contact_r52/qualify_all.py stage build cpu references smoke review before after pose air pairs prior follow verify regress
if ($LASTEXITCODE -ne 0) { throw "R52 checks failed" }
```

Review the sheets, match logs and remaining gaps before promotion. The following command checks the receipts and copies the exact tested image into a vacant playtest filename.

```powershell
& $python -B scripts/heavy_resource.py --task "R52 promotion" --timeout 7200 -- $python -B -u scripts/contact_r52/roster.py publish
```
