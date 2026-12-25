# R45 · Combined roster · December 24

[Play R45](../Playtest/EXTRA34-20261224R45-ROSTER-SRAM96.z64) · [Qualification](../artifacts/roster-r45/candidate/qualification.json) · [R44 fallback](../Playtest/EXTRA29-20261223R44-THROWS-SRAM96.z64)

## Start with Dragonite vs. Dr. Mundo

Use Project64 first, 8 MB of RDRAM and a **fresh, separate SRAM96 save**. The roster changed the save layout. Keep R44 and the individual builds with their original saves. Cold boot R45 without loading an old state. The [Project64 profile](../artifacts/roster-r45/candidate/Project64.rdb) identifies this ROM by its header checksums.

In VS, scroll through the bonus characters to **Dr. Mundo**, then move one more spot to **Dragonite**. On Dream Land, try Up Smash directly in front of Mundo, then Hyper Beam at both close and long range. Trade grabs, throw both ways and check that both players can jump. Rematch against Achilles and check flight into Body Slam near the ledge.

## Which builds are in here?

R45 keeps all 29 R44 packages, updates four of them and adds five. The [bonus list](../artifacts/roster-r45/candidate/portraits.json) starts at 1. The 34 extra packages include variants. The engine counts 131 slots including stock fighters, variants and special entries.

| Bonus position | Fighter | R45 ID | Source | Change from R44 |
| ---: | --- | --- | --- | --- |
| 11 | Achilles | 0x4D | [A10](achilles-throw-crash.md) | Redesign with the back throw repair |
| 16 | Core | 0x54 | [H04](base-human.md) | Added |
| 19 | Dr. Mundo | 0x57 | [M09](drmundo-embers.md) | Spinning cleaver, revised flames and repaired throws |
| 20 | Giant Dragonite | 0x58 | [D7](dragonite-stadium.md) | Added with the larger body, revised reach and hip colors |
| 22 | Kamek | 0x5A | [K9](kamek.md) | Added with broomstick recovery |
| 32 | Scorpion | 0x67 | [N56](mk-combo.md) | Longer opening after the spear pulls someone in |
| 35 | Stout | 0x6A | [H04](base-human.md) | Added |
| 36 | Sub-Zero | 0x6B | [N56](mk-combo.md) | Two-handed ice ball, rising uppercut and longer slide |
| 37 | Tall | 0x6C | [H04](base-human.md) | Added with his own taunt |

Boris, Bomberman, Cú Chulainn and the rest keep their R44 packages. The [input hashes](../artifacts/roster-r45/candidate/sources.json) record each complete package. Older standalone tests still use the IDs on their own pages.

## Limits

- **Project64 and N64 play remain open.** The [appender](../artifacts/roster-r45/candidate/append.log) warns about the 64 MiB console limit. This ROM is 88.4 MiB. The intended EverDrive-64 PRO settings are **SRAM96** and **Start Game / STD**. Hardware compatibility is unconfirmed.
- The offline checks cover menu allocation, file loading, input and combat logic. They cannot establish how the camera, effects, audio, controls or frame rate feel in a match. This integration leaves the fighters’ animation and artwork as delivered in the linked builds.
- All extras use a shared white flash when picked. Rodman still uses Mario’s portrait because his package has no portrait file. The other 33 use their supplied images or their paired variant’s image.

## What the checks cover

- [Boot](../artifacts/roster-r45/candidate/boot.json) checks the header, checksum, entry point and expansion data transfer. [Payloads](../artifacts/roster-r45/candidate/payloads.json) compares both fighter files and 1,039 animation files from the nine listed packages with their bytes in R45.
- The first attempt ran out of contiguous menu memory on three layouts. Sonic’s secondary model pulled in match files during selection. A separate [preview request](../artifacts/roster-r45/candidate/preview.json) keeps both original models and their main files, saves 338,560 bytes across five buffers and leaves the original match dependencies intact. The [same three menu cases](../artifacts/roster-r45/candidate/late-menu-allocations.log) now pass.
- The [portrait check](../artifacts/roster-r45/candidate/portraits.json) compares 28 unique images and executes 37 flash lookups. The build uses unsigned IDs for slots 0x80 through 0x82 in the affected menu and mode lookups. It [corrects 26 sound references](../artifacts/roster-r45/candidate/sfx.json) in generated Knuckles moves using the matching variants’ copies of the same events.
- [Dragonite](../artifacts/roster-r45/Dragonite/reach.json) passed 1,658,880 static contact samples against 128 standing opponents. These use two facings and three idle samples on flat ground, including close Up Smash and all 13 beam ticks. [Jump orientation](../artifacts/roster-r45/Dragonite/orientation.json), [throw releases](../artifacts/roster-r45/Dragonite/release.json), [Scorpion’s 28-tick opening](../artifacts/roster-r45/candidate/spear.json), Kamek’s prop handling, Mundo’s specials and [12 Base Human releases](../artifacts/roster-r45/candidate/human-throws.json) ran on the combined ROM.
- [All 131 slots](../artifacts/roster-r45/candidate/motion-heap.json) passed the animation allocation scan. [Seven four-player layouts](../artifacts/roster-r45/candidate/tag.json) exercised loading and replacements, including four Dragonites and a lineup with the three high-numbered variants.
- In a [four-player Dream Land simulation](../artifacts/roster-r45/candidate/matchup.json), Dragonite used an uncharged Up Smash in front of grounded Dr. Mundo. Mundo took **18%**. Dragonite, Mario and Kirby stayed at 0%. The test starts the attack with the game’s Up Smash routine and advances the scene through the hit.
- [524 throw inputs](../artifacts/roster-r45/candidate/dispatch.json) dispatched exactly once. [Eight Achilles and Mundo cases](../artifacts/roster-r45/candidate/release.json) reached the next grab search. The [24 ninja cases](../artifacts/roster-r45/candidate/ring.json) used N56’s common grab controller with three opponent and size combinations, both facings and both throws. [Scorpion’s back throw](../artifacts/roster-r45/candidate/Scorpion-jump-back.json) and [both Skellington throws](../artifacts/roster-r45/candidate/Skellington-throws.json) reached release and jump input for both players in four-player simulations.
- [81 roster regressions](../artifacts/roster-r45/candidate/regressions.log) and [six Skellington tests](../artifacts/roster-r45/candidate/skellington-tests.log) passed. The [22 reference ninja source tests](../artifacts/roster-r45/candidate/unit.log) use their pinned R44 manifests. N56 is covered separately by package hashes, compiled payloads and the spear and throw tests above.

## Reproduction

The [builder](../scripts/build_roster_r45.py) uses the retained R44 workspace, locked dependencies and the exact standalone packages. It stages a private workspace and applies the menu and ID changes there. Preserve the captured workspace. To rebuild, use a fresh destination in a copy of the script and keep the same receipts. The [verifier](../scripts/verify_roster_r45.py) uses the matching symbols and ROM. Run each check in a separate process under the shared lease. Only publish a new version to an unused filename.

```powershell
$py = '.venv/Scripts/python.exe'
& $py -B scripts/heavy_resource.py --task 'R45 Dragonite vs Mundo' -- $py -B scripts/verify_roster_r45.py matchup
```

ROM SHA-256 `5d2ad170becf5e8c2f021684cb9fc350b9359aa66e977e0e31d7ce897ff78e78`
