# Clippy · C01

December 26, 2026 · [Merged PR #1](https://github.com/miller46/smashremix-plus-extra/pull/1) · [Source on main](https://github.com/miller46/smashremix-plus-extra/commit/6e979873318b375dea5ed03f0292b6ad550d0e06)

**[Play C01 with 36 extra fighters](../Playtest/EXTRA36-20261226C01-CLIPPY-SRAM96.z64)** · [Project64 profile](../artifacts/clippy-c01/candidate/Project64.rdb) · [Checks and roster order](../artifacts/clippy-c01/candidate/qualification.json)

Choose **Clippy at bonus 15** between Boris and Cloud. His fighter ID is `0x53`. The 40 previous bonus entries keep their relative order. Fighters starting with Cloud move one slot later. For example, Cú Chulainn is now bonus 18, ID `0x56`. Zangief is bonus 41, ID `0x70`. This is a separate integration build. [R52](contact-r52.md) remains the daily pick for Gengar and the later contact changes.

Start cold with 8 MB RDRAM and **a separate blank SRAM96 save**. C01’s identity is `6a80e562e8ff80f1`. Keep R51, R52, and the smaller GitHub build’s saves and states separate. The 92,865,332-byte image is 88.6 MiB and exceeds the builder’s 64 MiB hardware warning. SHA-256 `5aaf65ceb2dca8536a17edafb50c90340e1803ae1473d7b26bfb16933f33c470`.

## The two rosters

The GitHub merge adds the contributor’s 72-file Clippy package and updates the historical Bomberman roster check. The merge tree matched the tested head `a58d020b`. I built the PR in a clean worktree using the locally available pinned Remix revision `c29554f`, the locked environment, the normal appender with banked96 and the assembler. The historical full29 script still expects its R8 inputs. I left that guard intact.

The remote branch has **30 extra fighters and 127 slots**. Its [boot check](../artifacts/clippy-pr1/boot.json), [Clippy checks](../artifacts/clippy-pr1/clippy.json) and [79 regression tests](../artifacts/clippy-pr1/regressions.log) passed offline. Its ROM SHA-256 is `4a0dadf16f81b19e7300ae353edd4be64a399da5c8e0767396463e3042c02adf`. The stock appender uses Mario’s selection portrait when a package lacks a portrait.

The local C01 build adds Clippy to [R51](polish-r51.md) and includes the [CPU attack selection repair](cpu-attack-crash-r51.md). It uses Clippy’s supplied stock image at integer scale for his bonus portrait. The bitmap occupies Roy’s former white flash tile. Roy and Clippy both use the shared white flash. The source package stays identical to the PR. The older ROMs, saves and private R52 work remain separate.

## C01 offline results

All **35 groups** passed on the released ROM, including the [81 regression tests](../artifacts/clippy-c01/candidate/regressions.log). All 35 existing fighter source inventories match R51. The compiled checks also exercise the new IDs and the shifted file table.

- [Clippy and CPU checks](../artifacts/clippy-c01/candidate/clippy.json) verify 133 fighter slots, 48 exact animation payloads, the processed model and fighter data and eight jump targets. The callback checks simulate weapon allocation, the weapon limit, a repeat throw, and cleanup for Clippy and both Kirbys on all four ports. Seven CPU selector replays use the new ROM’s code and fighter IDs in the preserved match state.
- [Portrait checks](../artifacts/clippy-c01/candidate/portraits.json) cover all 41 bonus entries and 43 flash cases. The portrait file matches R51 outside the single bitmap. [Tag Team](../artifacts/clippy-c01/candidate/tag.json) includes swaps in both directions between Kirby and Clippy and the new upper boundary of the fighter table.
- In the [Dream Land simulation](../artifacts/clippy-c01/candidate/clippy-jabs.json) two Clippys jabbed at the same time on ports one and three. Mario and Kirby each took 3%. Both attackers were back in idle on tick 22. This covers just the opening jab.
- Clippy moves as a unit during idle. The Dragonite fixture checks for his exact `ReviveWait.bin`, 25 joints and one moving track. The other fighters retain the existing multi-track requirement. [Dragonite’s reach tests](../artifacts/clippy-c01/Dragonite/reach.json) covered 130 opponents.
- The assembler still reports three existing warnings about Kazuya’s and Meta Knight’s action parameters. Neither build adds an assembler warning for Clippy. The appender warns about Clippy’s high placeholder sound IDs. His named announcer, chant and paper throw resolve to `0x062B`, `0x062C` and `0x062D` in C01. Listening checks are pending.

## First two matches

1. Select Clippy on both ports with different colors. Check the entrance bubble, turn around, tap A and throw a paper airplane with neutral B. Try another throw while it is airborne. The sheet should return when the first airplane disappears. Try the checkmark forward smash, wire tornado and recovery from both sides. Hold down to test fast fall.
2. Pick Kirby against Clippy. Copy the airplane and trade shots. Lose a stock while a plane is out, then throw again after respawning. Check applause, the announcer and the results screen. Return to select, choose Roy and then Clippy, look at both flashes and rematch.

Jack’s Project64 and N64 results are pending. Listen for the actual audio, watch the bubble while two fighters are moving and check transitions between moves. The contributor supplied the exported fighter. The package has no editable Blender scene. Playback, rendering and the artistic quality of the 48 clips remain unreviewed in a live match.

## Rebuild locally

The overlay uses the matched local parent workspace, its verified Playtest copy, the pinned source inventory, the user's cartridge and the local comparison fixtures. Start with a fresh `artifacts/clippy-c01` location. Preserve existing results before rebuilding. Use the shared lease for each step.

The original R50 stage and Tag Team hashes protect a smaller roster. Clippy inserts 53 file IDs. C01 pins the resulting sources before and after the stability patch. Compared with the original files, only 14 stage references and 23 Tag Team references increase by 53, plus one Clippy preload for Mario’s move set.

```powershell
$py = '.venv/Scripts/python.exe'
foreach ($task in 'build','suite') {
    & $py -B scripts/heavy_resource.py --task "Clippy $task" --timeout 7200 -- $py -B -u scripts/clippy/roster.py $task
    if ($LASTEXITCODE) { throw "Clippy $task failed" }
}
```
