# R51 · CPU attack selection freeze

December 26, 2026 · [Project64 frame](../artifacts/crash-r51-20261226/window.png) · [R51K test ROM](../artifacts/crash-r51-20261226/candidate/EXTRA35-R51K-CPU-TEST-SRAM96.z64) · [Project64 profile](../artifacts/crash-r51-20261226/candidate/Project64.rdb) · [Offline replay](../artifacts/crash-r51-20261226/candidate/replay.json) · [Boot checks](../artifacts/crash-r51-20261226/candidate/boot.json)

**Use [R52 from Playtest](../Playtest/EXTRA35-20261226R52-CONTACT-SRAM96.z64) for CPU Ken and CPU Ryu.** Lowering the CPU level can still trigger the crash on R51. R50 and the discarded R52 candidate beginning `633dd28a` also have 20 weight slots and the same oversized attack lists.

## What froze

Jack’s Project64 3.0.1.5664 session was running R51 on Gym Leader Castle with 6:44 remaining. The four level 10 CPUs were Sonic, Dragonite, Sub-Zero and Ken in port order. Ken was standing on the ground and targeting Dragonite. The emulator responded but the game thread had stopped on a read exception. I captured the window and guest memory without sending inputs, restarting or saving over the session.

The resident cartridge matched the R51 SHA-256 `c9ef32a79efce6a32b0357d88b1b73e6bbcb5d612993d06eccc4a363e4b8df26`. Thread 5 at `0x80040CE0` recorded cause `0x08`, PC `0x80132740`, bad address `0x7E60E604` and return address `0x80132584`. Its fighter pointer `0x80270678` belongs to P4 Ken, ID `0x5D`.

The selector keeps weights starting at stack offset `0xBC` and command IDs at `0x10C`. That leaves room for 20 four-byte weights. All 22 of Ken’s ground options qualified. Weights 21 and 22 overwrote the first two command IDs at `0x80043A64` and `0x80043A68`. The draw selected the first entry. Instead of the grounded Up B command `0x0D`, the CPU passed the cumulative weight bits `0x3F82B941` to the command lookup. Indexing `0x80560100` with that value produced the exact bad address. Which options qualify and which one wins the draw explain why the freeze can be intermittent.

## Test build and scope

**R51K is a separate 35-fighter SRAM96 test build.** Cold boot with 8 MB RDRAM and a backed-up save. Try the same four level 10 CPUs on Gym Leader Castle. Let Ken fight Dragonite up close, finish the round and rematch with Ryu in P4. The live rematch, N64 play and full release suite remain open. Keep this image separate from the daily release.

The [source patch](../scripts/cpu_attack_slots/AI.patch) moves weights to `0xAC` and the temporary selection index to `0xA8`. Both arrays now hold 24 entries without moving the stack frame or trimming attacks. Across 66 distinct normal and level 10 tables, the largest lists have 23 grounded and 18 aerial entries. The new ROM differs from R51 in 25 instruction bytes and six checksum bytes. All symbol addresses match. The assembler renumbered some generated labels.

R51K SHA-256 `3ac9dbc7c9a35a5642fcf38c82a43d54f92f250db828511a8119b31cab57bd01` · Project64 key `56102FB7-AA3A2275-C:45`

The [offline replay](../scripts/cpu_attack_slots/replay.py) clears the selector stack, restores the random seed and runs the compiled selector and command lookup. It supplies cosine at zero and models the positive conversion used by the input delay. R51 reproduced the original fault, including the saved weight and command arrays. R51K dispatched Up B through `0x801881A0` and returned normally. The Ryu case substitutes ID `0x67` in the same position. A separate synthetic case widens the target to admit all 23 Ryu options. Two level 9 draws per fighter check the second command and an unaffected later command. Five of the seven R51 cases faulted. All seven R51K cases returned valid routines. These checks stop before the resulting attacks play.

## R52 and later builds

R52 `ce36e81d` passed [all 33 offline groups](../artifacts/contact-r52-cpu/candidate/qualification.json) and [all seven CPU replays](../artifacts/contact-r52-cpu/candidate/cpu.json) with its own compiled selector and relocated tables. The check covered 132 IDs and 66 distinct attack tables. I verified the Playtest copy against both receipts. A live match on R52 is still pending.

The [default AI source](../smashremix_overwrite/AI.asm) and [roster manifest](../scripts/roster_r50/inputs.tsv) now supply the same 24-slot selector. [The installer](../scripts/cpu_attack_slots/install.py) can upgrade a stale generated copy before assembly. Only the named R50 and R51 archive rebuilds reverse the patch to reproduce their original checksums. Run `.venv/Scripts/python.exe -B -m unittest tests.test_cpu_attack_slots` to check both paths. Check both attack lists for every registered ID before promotion. Recheck the 24-entry limit when adding moves.

Upstream [issue #78](https://github.com/joaorb64/smashremix-plus-extra/issues/78) and [PR #79](https://github.com/joaorb64/smashremix-plus-extra/pull/79) cover the newer selector on upstream main. That version already checks for 20 slots. The proposed branch skips further options once those slots fill. Our 24-slot selector retains all current options.

To repeat the R51 comparison locally, run `.venv/Scripts/python.exe -B scripts/cpu_attack_slots/replay.py` with the saved capture and both builds present. The local guest snapshot is `artifacts/crash-r51-20261226/dfe40000.ram`. The assembler, captured RAM, ROMs and logs stay outside Git.
