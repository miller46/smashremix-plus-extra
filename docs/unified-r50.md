# R50 unified roster

This full roster combines the 34 extras in R49 with Gyarados and updates four existing slots. The build selects one matched revision per fighter. It carries forward the R49 contact work, the Sub-Zero landing repair, the Bomberman sprite repair and the earlier memory and throw fixes. Earlier standalone ROMs and development branches remain available as history.

## Playtest

Open `EXTRA35-20261225R50-UNIFIED-SRAM96.z64` from your local `Playtest` folder or reproduce it below. Start cold with **8 MB RDRAM and a fresh, separate SRAM96 save**. The roster changed and so did its save identity. Leave older saves and states separate. The file is 92,826,836 bytes (88.5 MiB), above the builder's 64 MiB console warning. Hardware and flash cartridge compatibility require a separate test.

The table uses one-based positions in the 40-entry bonus list. The hex values are the fighter IDs in this exact build.

| Fighter | Revision | Bonus | ID | First check |
| --- | --- | ---: | --- | --- |
| Blitz | B08, including B06's larger football | 12 | `0x4E` | Throw the football, grab in both directions, then try an aerial landing |
| Gyarados | G5 | 22 | `0x5A` | Aim on the ground and in the air, interrupt the beam and recover |
| Mises | L7 | 29 | `0x64` | Hit a low target on either side with the book, then land out of Up B |
| Rodman | P10 | 31 | `0x66` | Use the floor slam and the aerial dive, then respawn in a mirror match |
| Zangief | Z10b | 40 | `0x6F` | Cycle through the end of the list, steer the lariat and try a missed grab |

Try a four-player match with the incoming fighters. Swap Blitz and Skellington into the same match and check both throw directions. Then try Tag Team with Gyarados → Blitz, Rodman → Dragonite, Zangief → Dr. Mundo and Mises → Scorpion. Lose a stock on each port, return to character select and rematch. For any freeze, keep the build, stage, costumes, port order, last input and screen or exception address.

## Rebuild from Git on Windows

Use the [setup steps](character-workflow.md#set-up-a-checkout) on the `roster-r50` branch. You need the pinned submodule, the locked environment, and your own USA `smashremix/roms/ssb.rom`. The original ROM and all resulting cartridges stay local.

```powershell
.\.venv\Scripts\python.exe -B scripts/heavy_resource.py --task "Reproduce R50" --timeout 3600 -- .venv/Scripts/python.exe -B -u scripts/roster_r50/rebuild.py
```

The wrapper prints a new directory under `artifacts/roster-r50-rebuild-*`. The named ROM appears there after its SHA-256 matches the reference. The candidate directory contains the matched symbol log, character IDs, file definitions and save layout.

| Check | Expected value |
| --- | --- |
| Cartridge SHA-256 | `4cc7ebfce8b8410109b989a93da73accd2d2efad932c59786efd7c743a0e9f92` |
| Project64 database key | `55F5F23D-DE792EC6-C:45` |
| SRAM96 identity | `f6c11c6fedc5787e` |
| Registered slots | 132 including engine entries, with 35 extra packages |

## How it fits together

- [The input list](../scripts/roster_r50/inputs.tsv) gives the SHA-256, destination and Git source of each file. A dash means the path is unchanged. The suffix `|crlf` restores the release's Windows line endings. Numbers following `|crlf:` identify the lines that kept a single LF in a mixed file. [Roster inputs](../roster/r50/) supply files unavailable at the normal package paths. The builder reads Git blobs from HEAD and the pinned submodule so an unfinished local edit cannot silently enter the release.
- [The builder](../scripts/roster_r50/builder.py) shares one white selection flash and reuses two flash image blocks for Rodman and Gyarados. It keeps the underlying stock portraits. It isolates shield-color labels and installs a single hand selector for Blitz and Skellington. Blitz releases forward and backward using distinct native release flags.
- [The runtime patch](../scripts/roster_r50/runtime.patch) checks surrounding lines and [both file hashes](../scripts/roster_r50/pinned.json). An early assembly inserted a Tag Team queue check before the pointer was initialized. The checked patch puts the load first and validates the queue before it is used.
- The [reference checks](../scripts/roster_r50/check.py) use historical local ROMs and captures. They remain separate from the portable rebuild. For a new release, update the matched inputs, review the generated assembly, rerun checks against its new IDs and publish a new filename and digest.

## Evidence

The Git rebuild matched the tested cartridge byte for byte. The local reference suite passed all 24 groups and five incoming fighter checks, including 81 regression tests.

| Area | What passed offline |
| --- | --- |
| Boot and selection | Boot image, 40 bonus entries, Z/R cycling on eight screen and port combinations, portraits, and both preview load orders against DK for all five updates |
| Memory and transitions | Motion allocation and menu bindings across 132 slots, item and projectile allocation failure, nine Tag Team lineups, high fighter IDs through `0x83`, save layout and bank boundaries |
| Throws | Four grab input paths per slot, 528 total. Blitz and Skellington hand selection, release and victim velocity. Zangief's four releases and 24 attachment cases. |
| Four-player Dream Land | Dragonite hit Dr. Mundo for 18%. Scorpion caught a jumping Jigglypuff, threw backward and both players jumped. Skellington threw in both directions for 10% each and both players regained control. |
| Previous crash cases | Sub-Zero's landing path replayed from the earlier capture, Bomberman's world sprite checks, and the Tag Team queue cases that failed on the first R50 assembly |
| Newly integrated specials | Gyarados aim, failed allocation, exits and water attachment. Mises ground and air callbacks, stale state and landing. Rodman's basketball payload and preview. |

The character-select test used to read until a zero byte. At 40 entries the list fills an aligned word, so the test accidentally counted the following pointer. It now stops at the next symbol and checks both compiled wrap limits.

**Open checks.** These are CPU fixtures and data checks. Controller play in Project64 and physical N64 operation are pending. The appender still reports the older sound-mapping and HUD warnings. The build remaps the 26 Knuckles sound references using their paired exports. As in R49, the assembler skips unsupported GrabWait edits for Kazuya and Meta Knight and a CaptureWait edit for Meta Knight. Exercise those holds during manual testing.
