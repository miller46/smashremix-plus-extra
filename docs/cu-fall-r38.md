# Cú Chulainn, Tag Team and Hyrule Castle · R38

[Play the full roster](../Playtest/EXTRA29-20261219R38-CU-TAG-CASTLE-SRAM96.z64) · [Compare falls at full or reduced speed](../artifacts/cu-r38/review/index.html)

Use **SRAM96** and **Start Game / STD**. Keep a separate blank save for R38. Adding an animation shifted generated File IDs and the build's save identity changed from `fa896e16a4241173` to `4c06a098c870aff6`. The extra roster order is unchanged. The [save guard](sram96-banked-candidate-v1.md) blocks writes to a nonblank incompatible save. No save was opened, migrated or reset.

Full ROM SHA-256 `65c90e4cd67b8d21171c1b62c952eb7c69704b7caa81d70fcb97bac6806dc08e`. Cú is 0x54, Bomberman is 0x4F. The Cú-only build is a development check.

## Four-player Tag Team

Jack saw MALLOC OVERFLOW while loading a match on EverDrive64. He recalled possibly one extra fighter. The exact queues are unknown. In an offline replay of the compiled initial loading hook with Mario, DK and Luigi, R37 reached the native allocator's refusal branch at 0x80006D30 for two fourth fighters.

| Fourth fighter | R37 requested bytes before first alignment | R37 port limit | R38 port capacity | R38 four-port total |
| --- | ---: | ---: | ---: | ---: |
| Blitz | 361,904 | 311,296 | 361,920 | 528,240 |
| Gengar | 445,488 | 311,296 | 445,504 | 611,824 |

The [Tag Team override](../artifacts/cu-r38/workspace/smashremix_overwrite/TagTeam.asm) loads shared files first. It measures each resolved Main and its same-model variants using the game's recursive File size routine, with one visited list per family. Each port reserves its largest queue entry plus 16 bytes for initial alignment. Swap selection skips free arenas too small for the incoming family. Four active heaps and eight ownership records remain separate from character select.

The [compiled cases](../artifacts/cu-r38/candidate/tag.json) covered two R37 failures, nine R38 four-port loads, 28 replacement searches and all 24 entries of one resolved Random queue. Fourteen source and compiled Tag Team controls passed. An [independent File-table walk](../artifacts/cu-r38/candidate/size_check.json) agreed with the compiled size routine for all 124 non-placeholder IDs. At most 21 of 64 visited IDs were needed with just the two common files present.

The fixture runs the actual setup hook, native File loading, allocation, variant setup and slot search. It supplies descriptors, a task heap, DMA, decompression and particle services. It excludes full stage and actor allocation, stock loss and live rendering. A heavy combination of queues can still require more than the old total reserve. The physical ceiling remains in force. The match on Jack's cartridge and every possible lineup are unverified.

## Bomberman at Hyrule Castle

Jack saw the buildings change color and look increasingly broken on EverDrive64. The [R38 graphics check](../artifacts/cu-r38/candidate/castle.json) compares both compiled ROMs. R37 left lighting disabled after the bomb, six blast phases and three sprites. Sprites also left point filtering enabled. R38 restores lighting and back-face culling, and restores bilinear filtering after sprites. All 22 changed bytes follow the final triangles. The [derivation](../artifacts/cu-r38/workspace/scripts/bomberman/graphics_exit.py) checks the parent resources and preserves sizes, vertices, palettes and pointers.

The check covered 783 Castle commands across 15 roots and three nested lists. No filter write was found in Castle's lists. The stage, masonry, background, both fighter models and Cú's spear match R37. Offline inspection can verify command order within a list. It cannot establish the live draw order, cumulative hardware behavior or the cause of the progressive damage. **The Castle report remains open.** Compare the stone towers at spawn and after several minutes of bombs, explosions and specials. If it recurs, note whether a fresh match clears it.

## Cú's falling guard

[Ordinary descent](../artifacts/cu-r38/review/fall.gif) · [Up B and landing](../artifacts/cu-r38/review/up-b.gif) · [Blender controls](../artifacts/cu-r38/workspace/scripts/cu_chulainn/r38/fall.py)

Fall (0x1A) and FallAerial (0x1B) share a 32-tick loop. The shield moves forward as the knee tucks, his gaze drops, then the front boot reaches for the floor. That covers a return to ordinary fall after hit recovery. Damage, tumble, jump and air control keep their existing behavior. FallSpecial (0x3A) opens the guard in a 38-tick loop after the rising cut. LandingSpecial (0x3B) absorbs the impact and returns to idle in the existing 14 animation ticks. Landing speed, drift, hitboxes and attack timings are unchanged.

The saved scene was reopened and all three Actions exported byte-for-byte. The [native body playback check](../artifacts/cu-r38/review/capture.json) exercised both loops twice and the 14-tick landing, plus entry from the FallAerial binding. The last landing pose matches the first idle pose. Across the 25 visible joints the largest matrix element difference from the decoded tracks was below 0.000012.

**Visual review.** At the same scale from both sides, R37's ordinary crouch barely changes and the special fall reads as standing. R38 separates the two silhouettes. The shield leads the ordinary descent, the spear hand floats upward after Up B, and the bent-knee catch settles into guard. This is a provisional judgment from offline sequences. The HTML preview uses 60 ticks per second, includes two sides and slower speeds, and holds the camera fixed on the actor. The example touchdown time is illustrative. Live transitions after damage, different jump heights, slopes and interruptions remain open. Other movement and attack families had no new artistic review.

## Build and verification

Source checkpoint `codex/cu-chulainn-r38` over `codex/cu-chulainn-r37`. The [matched R38 workspace](../artifacts/cu-r38/workspace) preserves both actors' source material, plus [scoped](../artifacts/cu-r38/scoped/build.json) and [full](../artifacts/cu-r38/candidate/build.json) receipts. No emulator or hardware run is claimed.

The [qualification record](../artifacts/cu-r38/candidate/qualification.json) covers offline boot, 126 roster slots, 81 stability tests, 23 Bomberman callback tests, all 49 Cú animation resources, 184 special contact cases, 40 rapid-A sequences and 36 up-tilt cases. The three fall bindings use native full-pose playback. The strike, shield and recovery commands and the active spear paths are unchanged. The full build also passed Bomberman's package lineage check and six floor controls. All 46 retained Cú clips and 2,723 other fighters’ animation records matched R37 by name.

The recipe in [scripts/cu_chulainn/r38](../artifacts/cu-r38/workspace/scripts/cu_chulainn/r38) starts from the matched R37 workspace, preserves the canonical InputDelay and locked tools, and writes isolated outputs. Use the repository heavy-resource wrapper once per job. Stage, bake, package and build both scopes before verifying. The component checks are in `verify.py` and `guard_check.py`. Review the assembled output before promoting it.
