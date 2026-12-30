# R54 · 40 extra fighters

[Open the local cartridge](../Playtest/EXTRA40-20261229R54-ROSTER-SRAM96.z64) · [Project64 profile](../artifacts/roster-r54/candidate/Project64.rdb) · [Offline results](../artifacts/roster-r54/candidate/qualification.json)

R54 keeps the 35 matched [R53](recovery-r53.md) fighters and adds these five. Age of Empires remains in development and has no slot in R54. The separate Boris Strikes experiment stays on its own build.

## Start a match

Cold boot with **8 MB RDRAM and a new SRAM96 save**. Keep your R53 save and old states separate. The 92.7 MiB image exceeds the builder’s 64 MiB console warning. Physical N64 and flash cartridge compatibility are unverified.

The bonus list has 45 entries, counting from 1. Use Z or R to cycle through the bonus portrait.

| Fighter | Bonus | ID | First check |
| --- | ---: | --- | --- |
| [Cartman C05](../extra_characters/Cartman/README.md) | 15 | `0x53` | Complete Down B three times, try a spinning down smash, then check size after a KO. |
| [Clippy C01](clippy-c01.md) | 16 | `0x54` | Fire a paper airplane, watch the sheet return and try a Kirby copy. |
| [Earthworm Jim J04](../extra_characters/EarthwormJim/README.md) | 23 | `0x5B` | Tap B once, then hold it. Check the helicopter at both ledges. |
| [Hulk H05](../extra_characters/Hulk/README.md) | 26 | `0x5E` | Try neutral B on the ground and in the air. Listen for a grunt and clap. The spoken word is still missing. |
| [Optimus Prime P05](optimus.md) | 34 | `0x69` | Transform with Down B, ram the other player and return to robot form. Try jet recovery below the ledge. |

**Two controllers on Dream Land.** Pick Hulk against Cartman. Interrupt a gulp with Thunderclap, let Cartman finish the next one, then take a stock. Return to selection and rematch as Optimus against Jim. Check that both players keep control and that their portraits, sounds and stock icons follow the new picks. Record the stage, port order, last input and any exception address if a match freezes.

## Rebuild from Git

Use the [Windows setup](character-workflow.md#set-up-a-checkout) with the pinned submodule, locked environment and your own USA `smashremix/roms/ssb.rom`. The ROMs, saves and local test captures stay out of Git. Run from the repository root on the `roster-r54` branch.

```powershell
$py = '.venv/Scripts/python.exe'
$env:PYTHONUTF8 = '1'
$env:R54_FOLDER = 'roster-r54-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
& $py -B scripts/heavy_resource.py --task 'Rebuild R54' --timeout 3600 -- $py -B -u scripts/roster_r54/release.py build
if ($LASTEXITCODE) { throw 'R54 build failed' }
```

The [builder](../scripts/roster_r54/release.py) prints the versioned cartridge path under `artifacts/` after comparing it to the release hash. It reconstructs the R50 inputs and R51 through R53 changes, checks the original inventory, and reads the five added packages from pinned Git trees. This keeps unrelated changes in the checkout out of the roster.

| Check | Expected value |
| --- | --- |
| SHA-256 | `5a39411c48480ad6b9ac75fe819752717885899f97570c80afe3129b3823698f` |
| Size | 97,194,584 bytes |
| Project64 key | `DF057356-257246FF-C:45` |
| SRAM96 identity | `24c78b4cb27a3095` |
| Registered slots | 137 including engine entries |

## Integration checks

All 42 offline groups passed on the same image. The following results came from game code running in the Dream Land test fixture.

| Match | What happened |
| --- | --- |
| [Hulk](../artifacts/roster-r54/candidate/Hulk.json) | Thunderclap dealt 16% to Mario. A second Hulk hit Kirby for 18%. Both returned to idle after the recovery sequence. |
| [Cartman](../artifacts/roster-r54/candidate/Cartman.json) | The normal baton hit for 14%. After one gulp the other Cartman grew to 1.25× and hit for 18%. |
| [Optimus Prime](../artifacts/roster-r54/candidate/Optimus.json) | Both trucks hit for 19%, parked, unfolded and returned to idle. |
| [Earthworm Jim](../artifacts/roster-r54/candidate/EarthwormJim.json) | The ray hit for 2%, the whip for 11%. Holding B fired three shots seven ticks apart. Up B reached a landing. |

All five newcomers loaded in both selection orders against Donkey Kong. In the [four-player Dream Land simulation](../artifacts/roster-r54/candidate/mixed.json), Hulk jabbed Cartman for 4% and Optimus jabbed Jim for 3%. Both attackers returned to idle. In a [separate match](../artifacts/roster-r54/candidate/scene.json), two Clippys hit Mario and Kirby for 3% each.

The [13 Tag Team lineups](../artifacts/roster-r54/candidate/tag.json) included Hulk → Clippy, Cartman → Hulk, Optimus → Cartman and Jim → Optimus in a single match. The roster passed four grab-input checks per slot, seven Ken and Ryu CPU replays, 81 regression tests and 22 unit tests.

The new portrait tiles replace five white selection flashes. The affected characters share a single white tile. All stock portraits and the rest of the bank match R53. The new file IDs move 14 stage references and 23 existing Tag Team references. [Pinned hashes](../scripts/roster_r54/relocated.json) cover both sources before and after applying the stability fixes.

The larger image loads its boot payload from 72 MiB. A superseded padding write at `0x3E7FFFF` previously changed a byte in Tall’s back throw. R54 removes the write before assembly and compares the entire packed file table and data against the injected image. Only the corrected cartridge qualifies for Playtest.

The [reference tests](../scripts/roster_r54/qualify_r54.py) use historical local fixtures and the original R53 workspace. They run under the same lease with `suite` in place of `build`. The local `publish` step checks the results against the same ROM and verifies the copy in Playtest. Neither step is required to reproduce the cartridge.

Jack’s Project64 and hardware matches are still open. The offline checks do not evaluate rendered motion, audio playback or controller feel.
