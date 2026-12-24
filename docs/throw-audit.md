# Throw crashes across the roster · December 23

**Update · [R44 fixes all four full-roster cases](throws-r44.md).** Use the [R44 SRAM96 build](../Playtest/EXTRA29-20261223R44-THROWS-SRAM96.z64) for the match retest. The findings below describe the earlier builds.

**Scorpion has the same bug as [Achilles A09](achilles-throw-crash.md) in N52 and N53.** The timing fits Jack’s report after the N53 handoff. We don’t have the exact ROM or a trace from that match. Both ninjas switched to the engine’s capture logic in [N54](mk-ring.md). Try [N56](../artifacts/n56/MK-COMBO-20261220-SRAM32.z64) with a separate 32 KB save. Grab, throw backward, grab again, then throw forward. Repeat facing the other way.

| Builds checked | Recursive throw request before release |
| --- | --- |
| Full roster R6, R42 and R43 | Achilles 0x4D, Dr. Mundo 0x56, Scorpion 0x64 and Sub-Zero 0x67. The other 25 added fighters passed. |
| Ninja pair N52 and N53 | Scorpion 0x4D and Sub-Zero 0x4E |
| Ninja pair N54, N55 and N56 | None |
| Dr. Mundo M06 and M07 | Dr. Mundo 0x4D |
| [Dr. Mundo M07b](drmundo-aerials.md) · [Separate retest](../artifacts/drmundo/aerials/M07b/hold.json) | None |
| Achilles A09 | Achilles 0x4D |
| [Achilles A10](../artifacts/achilles/redesign/throw-fix/A10/ssb64asm_extra.z64) | None |

Boris passed in all three full rosters, including R6 from the day of the December 11 report. His throw crash remains open. The initial audit left the original ROMs untouched.

## What the engine did

N53 Scorpion installed his grab input handler at +0x9D8, the callback used when leaving a hold. The normal input handler remained at +0x9DC. A back throw requested action 0xAA, called Scorpion’s handler on the way out, and requested 0xAA again before the first status write. Each nested request took 288 more bytes of stack. Forward throws did the same with 0xA9. The failure comes before the spear, attachment change, damage or release.

In the offline runner, changing only the store from `AC8809D8` to `AC8809DC` cleared all 76 failing cases and kept the original direction. This is the same change shipped in A10. In R43 the stores are at 0x805D6D68, 0x805F020C, 0x8061DEB0 and 0x806284A0 in the order shown above. These addresses are specific to R43. Apply any future repairs in the matched fighter sources and rebuild. The active Mundo work stays with its owner.

## Evidence and limits

[First 11 builds by slot](../artifacts/throw-audit/native.json) · [M07](../artifacts/throw-audit/m07.json) · [Runner](../scripts/audit_grab_wait.py)

The runner verified each ROM and symbols against the build receipts. The full-roster and pair playtest copies also matched by SHA-256. Each of the 12 ROMs ran four cases per compiled slot, including variants and nonplayable slots. The 5,060 cases used a synthetic linked hold with Jigglypuff, each facing and each stick direction. This tests the common hold path even for slots that may never enter it in a match.

The runner executes the compiled callback installation, fighter hook, input dispatch and status change through the first status write or a second request. It sets +0x191 to 0x80 as in the saved A09 hold and checks that the engine reads both callback slots. The older Scorpion, Sub-Zero and Mundo grab tests called the handler directly and modeled input at +0x9D8. That skipped the distinction between input and exit. This check ends before animation, damage and release. No emulator or hardware match was run for this audit.

Run from the checkout in the locked environment. By default a recursive request fails the command. Use `--historical` only to collect evidence for affected builds.

```powershell
.venv/Scripts/python.exe -B scripts/heavy_resource.py --task "GrabWait audit" -- .venv/Scripts/python.exe -B scripts/audit_grab_wait.py artifacts/n56/Pair artifacts/achilles/redesign/throw-fix/A10
```
