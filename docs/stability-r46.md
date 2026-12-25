# R46 · Full roster stability · December 24

[Play R46](../Playtest/EXTRA34-20261224R46-STABILITY-SRAM96.z64) · [Offline results](../artifacts/stability-r46/candidate/qualification.json) · [Previous build R45](roster-r45.md)

R46 keeps the same 34 extra packages, fighter IDs and SRAM layout as R45. If a match runs out of space for another object, a shell or pickup effect may be missing. The affected moves and pickups can finish, and freed objects remain available for later use.

## One match to try

Cold boot in Project64 with 8 MB RDRAM and a separate **SRAM96** save. Keep R45 and its save intact. Avoid loading older save states. The [Project64 profile](../artifacts/stability-r46/candidate/Project64.rdb) matches the new header.

Pick **Snake** at bonus position 34 and **Giant Dragonite** at 20. Play Dream Land with items on. Trade Up Smashes and Dragon Rage while items are active, take a KO, then rematch. If play stops, record the platform, stage, fighters, last move or item and whether it happened after a rematch. A photo of the error screen helps.

**[Project64 stress test](project64-stress-r46.md)** · All 12 four-CPU rounds with High items reached results and returned to character select. Bomberman intermittently covered the arena in six matches. An additional four-player stock match crashed on landing from Sub-Zero’s airborne Down-B. Use R48 for both repairs. N64 play remains unverified. The 88.4 MiB image exceeds the appender’s 64 MiB console warning. The intended EverDrive-64 PRO settings are SRAM96 and Start Game / STD.

## What failed under pressure

The [replay](../scripts/stability_r46/probe.py) runs the assembled MIPS routines against controlled memory and service calls. It forces resource shortages that can be hard to reproduce in a normal match. Compare the [R45 run](../artifacts/stability-r46/before.json) and [R46 run](../artifacts/stability-r46/after.json). These are offline failure cases. We do not have a trace from a live crash that ties it to a particular one.

| Trigger | R45 | R46 |
| --- | --- | --- |
| Snake Up Smash, no weapon slot or no game object | Read address `0x74` through a null pointer | Returns the unused weapon slot and reaches the normal end of the attack. The success case still sets shell size and lifetime. |
| Cloaking Device, Lightning, Super Mushroom, Franklin Badge, P-Wing or Stopwatch with a full object pool | Each tried to write to `0x40` | Each skips the missing effect and continues. All six also registered when given a controller. |
| Stopwatch cleanup with the argument register deliberately overwritten by a simulated service | Unaligned read at `0x64E` | Clears the actual four-player table and releases the timer. It releases the background only if one exists. |
| Two regions with 64 bytes free each, one 144-byte object requested | Repeatedly switched regions and exceeded 1,500 instructions | Returns the engine’s object-limit failure without moving either cursor. Existing objects can still be recycled. |
| Four heap layouts with 512 contiguous bytes available | Reported 67,108,872, 64, 576 and 576 bytes | Reported 512 in all four. The low-memory limit now uses the largest aligned block available. |
| Last-stock count of 6 or 127 in a six-entry Tag Team queue with five as the starting counter | Read past the queue and returned IDs 255 and 161 | Uses the first entry. An invalid replacement slot or stolen-stock pointer leaves the current fighter available to respawn. |

## Other coverage

- [Allocation boundaries](../artifacts/stability-r46/pressure.json) include exact fits, short and unaligned blocks, recycling, the low-memory threshold and a bounded alternate heap. The new allocation guard covers growth of the game object pool. Other engine allocations and longer live sessions can still expose problems.
- [Projectile checks](../artifacts/stability-r46/after.json) exercised Dragonite, Dr. Mundo, Kamek, Sub-Zero, Blitz, Skellington and Rodman with no weapon slot, a capped object pool or insufficient room in both memory regions. The tests check that the weapon slot, stack and object count survive the failed request.
- In the same memory image for **64 cycles**, a P-Wing or Franklin Badge used the last free object. Snake tried to launch a shell. The item’s KO routine returned the object, cleared the player’s effect and left the heap cursor unchanged. The test rotated through all four player ports.
- [Stock and data-screen tests](../artifacts/stability-r46/candidate/queues.json) cover a real stolen-stock slot, bad pointers and random entries. Invalid starting IDs default to Mario in costume zero. The data screen now refreshes IDs 128–130, while 131 and 255 skip the lookup.
- The [animation and menu scan](../artifacts/stability-r46/candidate/motion-heap.json) covered 131 slots. [Seven Tag Team layouts](../artifacts/stability-r46/candidate/tag.json) included four Dragonites and the three highest fighter IDs. [524 throw inputs](../artifacts/stability-r46/candidate/dispatch.json) dispatched once each.
- The [81 roster tests](../artifacts/stability-r46/candidate/regressions.log) passed, including menu loading, particle memory, Training and SRAM96 checks.
- In [four-player Dream Land](../artifacts/stability-r46/candidate/matchup.json), Dragonite’s Up Smash hit grounded Mundo for 18% and left Mario and Kirby at zero. Both players cleared their grab state and accepted jump input after [Scorpion’s back throw](../artifacts/stability-r46/candidate/Scorpion-jump-back.json) and [both Skellington throws](../artifacts/stability-r46/candidate/Skellington-throws.json).

## Reproducing the checks

The [builder](../scripts/stability_r46/build.py) stages the retained R45 workspace, verifies the [source hashes](../scripts/stability_r46/inputs.json), applies the [runtime fixes](../scripts/stability_r46/runtime.patch) and includes the [memory checks](../scripts/stability_r46/Memory.asm). The tracked [Snake source](../extra_characters/Snake/SnakeSpecial.asm) includes the same fix for future exports. The original R45 packages and release remain intact. Carry the shared fixes forward when regenerating the roster from an older appender.

Use the locked environment. Run one command per process under the shared lease. The example replays the pressure cases on both builds.

```powershell
$py = '.venv/Scripts/python.exe'
& $py -B scripts/heavy_resource.py --task 'R46 pressure' -- $py -B scripts/stability_r46/build.py pressure
```

Use `queues` for the stock and data-screen replay. A rebuild requires a fresh destination with the retained R45 inputs. Run `build`, each check listed in the qualification receipt and finally `publish` with an unused release filename. Preserve the captured workspace and previous releases.

ROM SHA-256 `2626268af185b00a21731391bf387ffacb9cee8b18594f22545aa536dcbe290e`
