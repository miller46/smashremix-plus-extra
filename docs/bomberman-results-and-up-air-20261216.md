# Bomberman R17

[Play R17](../Playtest/EXTRA29-20261216R17-BOMBERMAN-SRAM96.z64) · [Compare R16 and R17](../artifacts/bomberman/r17-review/v1/comparison.html) · [R16 comparison ROM](../Playtest/EXTRA29-20261216R16-BOMBERMAN-SRAM96.z64)

Pick **Bomberman 0x4F**. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**. Jack approved the previous pass on falling attacks, ground reach and throws.

## Up air

The glove leaves the windup at the same time and travels in a rising arc above the visor. The back foot trails as he turns and eases into the fall. The punch can now connect for 12 frames, including late in the arc, with the same 8 damage, launch values and recovery timing.

| Compiled measurement | R16 → R17 |
| --- | --- |
| Active frames | 10–14 → 10–21 |
| Radius | 35 → 74 |
| Highest point above the fighter origin | 295 → 375 |
| Farthest forward point | 60 → 113 |

The offline input test used jump and up+A while facing both ways. It followed all 12 active ticks to the glove, then checked the exit to standing. A two-player match still needs to establish the spacing against moving opponents. [Animation](../artifacts/bomberman/r17-review/v1/UAIR.gif) · [Contact and landing data](../artifacts/bomberman-r17-20261216/candidate/native-File-delta.json) · [Controller trace](../artifacts/bomberman-r17-20261216/candidate/presentation/uppercut/actor.json)

## Bomb

The supplied arena GIF shows a nearly black shell with a small bright reflection, pale collar and short fuse. R17 keeps the 20° tilt of the whole prop. The same 144 shell triangles and 30 detail triangles fit in the existing resource. The reflection is baked into the shell, so it follows the bomb. The six explosion lists, damage, fuse timing and collision bounds remain unchanged.

The new finish reads clearly at the small comparison scale. Grounded Down B intersected the floor across 64.2 game units in the native draw test. [Bomb comparison](../artifacts/bomberman/r17-review/v1/bomb.png) · [Native floor, kick and blast](../artifacts/bomberman-r17-20261216/candidate/presentation/bomb-floor/floor.json)

## Name call and results

R16 used Microsoft David. R17 joins five short pieces of the supplied Remix announcer recordings into a single English “Bomberman!” call. The duration stays at 1.055 seconds. The compiled character select and winner tables both use 0x609. The results name is BOMBERMAN. [R16 name](../artifacts/bomberman/r17-work/r16.wav) · [New name call](../artifacts/bomberman/r17-call/announcer-decoded.wav) · [Sound and results checks](../artifacts/bomberman-r17-20261216/candidate/presentation/audio.json)

The old winner barely moved, and the losing slot also used the winner’s animation. On the new win, he bounces, springs into a star jump and finishes with his glove up. At frame 9 he smiles and shouts [“I did it!”](../artifacts/bomberman/r17-call/hero_victory_119.wav), the original recording from Jack’s Bomberman Hero cartridge image. The alternate win uses the stage-clear dance. Both poses read clearly from the front. The losing pose now loops two claps with a small nod. The character select dance is unchanged.

Adding a victory sample shifted 89 sound references in 14 other fighters. The comparison checked every changed reference against the original sound name, event parameters, compressed sample and predictor data. All matched. The remaining bytes in those fighter files stayed identical. [Compiled voice checks](../artifacts/bomberman-r17-20261216/candidate/presentation/audio.json)

[Winning hop](../artifacts/bomberman/r17-review/v1/VICTORY.gif) · [Applause](../artifacts/bomberman/r17-review/v1/LOSE.gif) · [Stage-clear dance](../artifacts/bomberman/r10-taunt-review-v2/stage-clear.gif)

## Coverage

The saved rig reopened with 118 actions, reproduced 41 clips and matched all 292 local package files. The 29-character expansion passed offline boot, motion sizing for 126 fighters, 23 bomb checks and all 79 roster tests. The changed clips were compared to R16 at the same scale. Other moves retain their prior reviews. [Export](../artifacts/bomberman/r17-public-replay-v1/export.json) · [Qualification](../artifacts/bomberman-r17-20261216/candidate/qualification.json) · [R16 notes](bomberman-reach-and-throws-20261216.md)

Live voice balance with the announcer and music, camera framing, results layout and attack feel remain open on emulator and hardware.

ROM SHA-256 `c5c2c882aec642c6d4ad2e46962c8085b1a4471910d3ca597516f8197e96a6c8`.
