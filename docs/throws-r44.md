# R44 · Full-roster throws · December 23

[Play R44](../Playtest/EXTRA29-20261223R44-THROWS-SRAM96.z64) · [Qualification](../artifacts/throw-r44/candidate/qualification.json) · [R43 diagnosis](throw-audit.md)

Start fresh with **SRAM96** and **Start Game / STD** on EverDrive-64 PRO. Grab, hold briefly, throw backward, then grab again and throw forward. Repeat facing the other way. Check that both players can jump after release.

| Fighter | R44 ID | Forward | Back |
| --- | --- | --- | --- |
| Scorpion | 0x64 | 8% | 9% |
| Sub-Zero | 0x67 | 8% | 9% |
| Achilles | 0x4D | 8% | 9% |
| Dr. Mundo | 0x56 | 9% | 10% |

These are the offline test values with a fresh move and no damage on the thrower. R44 uses R43’s moves. The individual A10, N56 and M07b builds have their own moves and 32 KB saves.

## What changed

The four fighters now put their grab input handler at `+0x9DC`. The exit callback at `+0x9D8` stays clear, so changing to a throw cannot ask for another throw before the first one starts. The [binary comparison](../artifacts/throw-r44/candidate/comparison.json) accounts for every byte. Only the four stores changed from `AC8809D8` to `AC8809DC`. Fighter IDs, animation, damage, timing, header CRC and SRAM layout match R43.

## Offline results

- [R43](../artifacts/throw-r44/recheck-r43.json) repeated the request in all 16 cases for these four. [R44](../artifacts/throw-r44/candidate/dispatch.json) passed all 504 cases across 126 compiled slots, including variants. These linked holds use Jigglypuff and the exit flag from the captured A09 crash. The test runs native input dispatch and status change through the first status write.
- [All 16 follow-through cases](../artifacts/throw-r44/candidate/release.json) ran the installed input handler, parsed the throw events, applied damage once, cleared both links and opened the next grab’s search window. These fixtures model status and resource loading, terrain, joint transforms and damage services. They stop before a second catch.
- In a [four-player Dream Land simulation](../artifacts/throw-r44/candidate/Scorpion-jump-back.json), Scorpion caught a jumping Jigglypuff, threw her backward for 9% and both accepted jump input. Mario and Kirby stayed at 0%. At the same spacing, [standing Jigglypuff was missed](../artifacts/throw-r44/scorpion-livepath.log). Reach is unchanged. This hold had the exit flag clear. The separate 504-case check sets it to exercise the original failure.
- The existing release checks passed, including 81 roster tests, four Tag Team layouts, fighter memory sizing and the static Castle check. [Ninja grab tests](../artifacts/throw-r44/candidate/grabs.json) covered 28 checks and 144 attachment samples. [Skellington](../artifacts/throw-r44/candidate/Skellington-throws.json) released once in both directions and both players could jump.

Project64 and N64 play remain open. Retry Achilles facing left against Jigglypuff at Hyrule Castle in Training Mode. Flick right after grabbing. The earlier Scorpion match has no trace, and Boris’s December 11 crash remains unexplained.

## Source

The matched release is on `codex/throws-r44`, based on `codex/boris-r43`, with the build workspace in `artifacts/throw-r44/workspace`. The ninja and Mundo manifests pin the corrected grab files. The historical Achilles receipt is unchanged. Its source check recognizes the exact R44 replacement. All [20 source checks](../artifacts/throw-r44/candidate/fighter-sources.log) passed. The [metadata record](../artifacts/throw-r44/candidate/metadata.json) accounts for the three manifest updates after assembly.

Run the focused checks from the checkout with the captured build present.

```powershell
$py = '.venv/Scripts/python.exe'
& $py -B scripts/heavy_resource.py --task "R44 throw regression" -- $py -B scripts/verify_throw_r44.py throw release
```

ROM SHA-256 `2e90f7ac9c38465f2dfe57f001a282de53b96ac1d77397a12f7e7ca2fef2342f`
