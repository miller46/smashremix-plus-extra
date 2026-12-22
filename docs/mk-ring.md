# Throws, taunts and character select · N54

[Two-fighter ROM](../artifacts/n54/MK-RING-20261220-SRAM32.z64) · [Interactive N53 comparison and audio](../artifacts/n54/view/index.html) · [Full-speed motions](../artifacts/n54/view/attacks.gif) · [Both fighters during the throws](../artifacts/n54/view/paired.png)

Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** with a separate save from R42.

## First match

Jack confirmed a crash while trying to throw with Scorpion after the N53 handoff. The exact file, platform, opponent, direction and point of failure are unknown. There is no confirmed live fallback for this interaction. Start a fresh match in N54.

1. Hover over Scorpion, lock in and listen for his name. Repeat with Sub-Zero. Unselect and reselect either fighter.
2. With Scorpion, grab Sub-Zero, hold briefly and throw forward. Turn around and throw backward. Repeat the grab after a miss and near a platform edge. Switch players. Check damage, release and the next input for both players.
3. Taunt with each fighter and move as the guard returns. If a crash recurs, record who grabbed whom and whether the freeze happened on contact, during the hold, on release or afterward.

## Motion review

Twelve changed clips across both supplied rigs. [Scorpion](../artifacts/n54/view/Scorpion.png) and [Sub-Zero](../artifacts/n54/view/SubZero.png) show the previous and current poses at the same scale. The viewer plays in place at 60 ticks per second. The GIF samples every other tick at nominal speed.

| Actions on both fighters | Offline verdict | Check live |
| --- | --- | --- |
| Grab, miss, pull and held pose | Acceptable offline. The two hands reach together and draw in. The last pull pose is also the start of either throw. | Short and long holds, misses and repeated catches |
| Forward throw | Acceptable offline. The knees dip and both arms drive forward. Release at tick 16 for 8% base damage. | Check contact against short and tall opponents. |
| Back throw | Acceptable offline with a close overlap during the lift. The hands pass over the shoulder and swing outward on recovery. Release at tick 18 for 9% base damage. | Check both silhouettes and launch direction at the stage edge. |
| Taunt | Acceptable offline. Scorpion beckons twice to his existing spear voice. Sub-Zero bows over his hands and snaps into a wide block. Both return to guard over 60 ticks. | Try an interruption and listen to the mix. |
| Selection | Acceptable offline. Hover stays relaxed. Scorpion crosses his arms, sweeps them apart and raises a fist. Sub-Zero salutes, bows and takes a wide guard. Slot 4 now shares the finite slot 3 animation. | Check reselection, simultaneous lock-in and the third results pose. |

Other acting, results screens, reactions, movement and specials remain unreviewed in this pass. The paired study uses the opposite fighter’s loaded Thrown2 animation and the measured attachment point through release. The two bodies are composited without a shared depth buffer. It omits stage collision, hitstop and flight.

## Evidence and limits

N53 had throw commands on both fighters. N54 removes the temporary joint substitution and custom capture callbacks. The exported right glove supplies the position for the native upright attachment on joint 29. The game handles capture, hold, victim movement, damage and release. The fighter hook retains the held jabs and aerial landings. No shared game code changed.

- [24 simulated throws and two misses](../artifacts/n54/Pair/grips.json) cover both facings, each direction, all ports across the cases and three sizes. The commands supply the throw data and release event. Each case applies damage once, clears both links and exits to idle. The test simulates contact, parts of status loading, floor queries, effects and knockback magnitude.
- [Compiled playback and audio](../artifacts/n54/Pair/loaders.json) checks all 26 tracks through catch and release, both selection slots and the announcer sample bytes and predictor books. Both [taunts](../artifacts/n54/Pair/taunts.json) reached idle. Scorpion requested his voice on tick 12.
- [Scorpion](../artifacts/n54/Scorpion-announcer.wav) and [Sub-Zero](../artifacts/n54/SubZero-announcer.wav) are decoded previews of new 16 kHz name calls synthesized locally with Microsoft David Desktop. The selection and winner tables use the same respective IDs, 0x609 and 0x60B. The previews omit the live game mix.
- The saved scenes reproduced all twelve changed exports. Both animation allocation scans covered 99 slots. [Attack regressions](../artifacts/n54/Pair/commands.json) include 200 landing cases, 372 aerial samples, 468 grounded samples and held punches.

The original crash has no confirmed fault address. These tests run offline. A Project64 or hardware match is still needed to clear the crash and judge the final audio and camera.

Continue from `codex/mk-ring` or `artifacts/n54/workspace`. ROM SHA-256 `fc4120d55799b92eef51a88a471180321430397c75c2928f60f6b899d06bfa68`.
