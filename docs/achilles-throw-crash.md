# Achilles A10 · Back throw

December 23, 2026 · [A10 test ROM](../artifacts/achilles/redesign/throw-fix/A10/ssb64asm_extra.z64) · [Compiled callback comparison](../artifacts/achilles/redesign/throw-fix/A10/dispatch.json) · [Saved hold replay](../artifacts/achilles/redesign/throw-fix/A10/hold-replay.json)

Jack reported that a back throw on Jigglypuff in Training Mode at Hyrule Castle stopped the game with no error screen. The Project64 recent ROM and the loaded Achilles code identify [A09](achilles-voice.md). Avoid A09 for throws. No earlier version is a confirmed live fallback for this interaction.

## The failure

The saved game memory showed screen 0x36, stage 0x04, Achilles 0x4D in GrabWait and Jigglypuff 0x0A in CaptureWait. Both links were still valid. Achilles faced left and the stick moved right from neutral. The nine outermost throw records requested 0xAA, the back throw. Repeated requests then exhausted the hold timer and switched to 0xA9, the automatic forward throw. This explains the mix of forward and backward requests in one frozen frame.

1. The native input dispatcher reads the fighter’s +0x9DC field. A09 left the ordinary grab input there and installed Achilles’s input handler at +0x9D8 instead.
2. A back input requests the new status at 0x8014A2B0. Before writing the status, the engine calls +0x9D8 at 0x800E6F84. Achilles was still holding Jigglypuff, so his handler asked for a throw again.
3. Each nested request took another 288 bytes of stack. The saved memory contains 77 copies of the return to Achilles’s handler at 0x8059FEE0. The overflow reached the game's exception strings. At 0x8003E440 the usual TLB diagnostic text was replaced by fighter and return pointers. This is consistent with the missing error screen.

The failure precedes the joint change, release and damage. Both directions use this route. A10 changes the store at 0x8059FB70 from `AC8809D8` to `AC8809DC`. The game now dispatches the custom handler once for input and leaves the exit field clear. Both throw animations, attachment, damage, timing, voice setup and all 76 motion files are preserved.

## Match check

Use **Achilles 0x4D**, separate **32 KB SRAM**. Start a fresh game without loading a frozen state. R43 remains the separate full-roster build on its own save.

1. Pick Training Mode, Hyrule Castle and Jigglypuff. Face left, grab, return the stick to neutral and flick right. Expect a back throw, one fresh 14% hit at zero rage, separation and control.
2. Repeat facing right, then throw forward for a fresh 11% hit. Try a held grab that times out and another catch immediately after release. Check the ledge and one two-player round.
3. Record Project64 and hardware results separately. A10 still needs a live retest.

## Evidence

The [A10 build receipt](../artifacts/achilles/redesign/throw-fix/A10/build.json) records SHA-256 `c1e2b31f56994e390a96bd7dd5482141f3ce6d990270a6a227b7920628eb6793` and 127 matched package inputs on `codex/achilles-a10`. The complete ROM differs from A09 at exactly one byte, offset `0x2D9FB73`. The A09 scene and art remain in the isolated package. The older full roster has not been promoted or modified.

[The dispatch test](../scripts/achilles/throw_fix/verify.py) runs the compiled callback table stores, the character hook, native input dispatch and the outgoing callback check on both ROMs. A09 enters two handlers where A10 enters only the input handler. The older test harness incorrectly put the interrupt in the exit field and simulated a status change without calling it. The corrected harness now checks the two fields separately.

[The match replay](../scripts/achilles/throw_fix/replay.py) uses an ignored local snapshot of the N64 game memory from Jack’s frozen A09 match. It restores the hold timer to 10 based on the saved requests, executes the game's callback installation and replays the captured stick input. For the forward control it reverses the horizontal input. A09 nests three requests before the test stops it. A10 loads the real paired animation data, runs the attached opponent's physics and applies damage once. The replay starts at the hold. It steps the relevant callbacks directly, supplies ROM transfers from the matching cartridge image and skips sound and graphic output. It does not simulate an entire emulator session or verify subsequent flight and landing.

| A10 replay | Release | Damage at zero rage | Achilles idle |
| --- | --- | --- | --- |
| Back throw on Jigglypuff | 12 | 14% | 29 |
| Forward control | 9 | 11% | 24 |

Both players’ grab links cleared. A new grab entered its search window on tick 4 after each throw. The replay does not force a second catch. [Twenty paired throw cases](../artifacts/achilles/redesign/throw-fix/A10/grips.json) separately checked both facings, variable catch timing, three rage levels, scaled opponents and mirror throws. Miss, timeout, button choice, takeover, interruption and missing release checks passed too.

[Boot checks](../artifacts/achilles/redesign/throw-fix/A10/boot.json), [allocation](../artifacts/achilles/redesign/throw-fix/A10/heap.json) and [motion routes](../artifacts/achilles/redesign/throw-fix/A10/routes.json) passed offline. The [ground checks](../artifacts/achilles/redesign/throw-fix/A10/ground.json) and [aerial checks](../artifacts/achilles/redesign/throw-fix/A10/air.json) exercise the corrected callback layout. No visual acting changed. The [previous paired review](achilles-throws.md) still applies. This pass did not reassess the other move families.

## Reproduce

From the locked environment, run each job from the checkout root through its own `scripts/heavy_resource.py` lease. Paths below are relative to `scripts/achilles`. Keep the previous matched A09 input set and use a fresh workspace.

1. Run `ground/stage.py stage --throw-fix`, `throw_fix/repair.py`, then `ground/stage.py A10 --throw-fix`.
2. Run `throw_fix/verify.py A10 full`. The dispatch and byte comparisons require both ROMs and no emulator. Only `throw_fix/replay.py A10` also needs the matching local game snapshot.
3. Run `throws/partner.py A10 --throw-fix`, `throws/verify_grips.py A10 --throw-fix`, `ground/verify.py A10 --throw-fix` and `air/verify_air.py A10 --throw-fix`.
