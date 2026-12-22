# Shared Mortal Kombat attacks · December 19

[Two-player ROM](../artifacts/n48/MK-ATTACKS-20261219-SRAM32.z64) · [Full-speed preview](../artifacts/n48/view/attacks.gif) · [Compare versions and rotate the camera](../artifacts/n48/view/index.html)

Pick **Scorpion 0x4D** and **Sub-Zero 0x4E** on the Remix base roster. Use **32 KB SRAM** and a save separate from R42 and the earlier Scorpion builds. R42 stays the daily full-roster build.

## First match

| Input | What to try |
| --- | --- |
| Neutral A | Tap once, tap twice, then hold. The high punches alternate every ten animation ticks. Release during each hand’s punch and watch for a clean return to guard. Try it on a shield and against a crouch. |
| Up Smash | Charge down near the rear heel and drive the right fist straight up. Compare standing in front with jumping over the fist. |
| Down Smash | Stand an opponent on either side. One low boot should cross the front first and pass behind on the same turn. |
| Forward Smash | Check the high roundhouse at close range and at the toe. Sub-Zero also has distinct high and low angles. |

Both jabs deal 3% before modifiers. I reduced the old second hit from 5% and lowered its knockback for the continuing string. The loop has no punch count limit. Whether a player can escape repeated hits at the wall or punish a miss needs a two-player check.

## Motion review

I used the [Scorpion guard build](scorpion-guard.md) and R42 Sub-Zero as the comparison. The [Scorpion](../artifacts/n48/view/Scorpion-compare.png) and [Sub-Zero](../artifacts/n48/view/SubZero-compare.png) sheets alternate old and new rows at the same scale. The [viewer](../artifacts/n48/view/index.html) shows the old two-tap sequence against ten punches and release. It omits hitstop, opponent reaction and charge pauses.

The high punches have a clear left and right shoulder rhythm. At both handoffs the packed joint positions match exactly on both fighters. The uppercut reads most clearly from the side because the body drops before the fist rises. The sweep stays low and carries the boot through a full revolution. At the midpoint the boot points toward the camera and briefly overlaps the supporting leg. The roundhouse has a high knee chamber and a distinct recoil. Sub-Zero’s longer limbs give him more reach, especially on the [angled kicks](../artifacts/n48/view/angles.png).

Review covered the two jabs, all smash directions and the guard joins. Tilts, special moves, aerials, grabs, throws, locomotion and presentation remain outside this motion review. Both models and the previous running, guard and falling clips are unchanged.

## Evidence and source

- [Compiled checks](../artifacts/n48/Pair/commands.json) cover 18 action rows, 12 consecutive held handoffs per fighter, remapped input, single and buffered taps, release, guard recovery, charge timing and 468 active limb samples across two facings and three sizes. Each kick is attached to the boot. The rear sweep opens a new hit window. Native status loading, item checks, the animation clock and audiovisual services have test doubles. The checks do not simulate a complete match.
- [Scorpion allocations](../artifacts/n48/Pair/Scorpion-heap.json) and [Sub-Zero allocations](../artifacts/n48/Pair/SubZero-heap.json) cover the 99 fighter IDs in this build. Both saved scenes reproduced all revised packets and body data. [Review inputs](../artifacts/n48/view/review.json) match the build receipt. Project64 and hardware results remain open.
- [Shared targets](../scripts/ninja_rebuild/arcade_moves.py), [rig adapters](../scripts/ninja_rebuild/arcade_author.py), [commands](../scripts/ninja_rebuild/arcade_package.py) and [CPU checks](../scripts/ninja_rebuild/arcade_checks.py) are on `codex/mk-arcade-attacks` with both matched packages. Continue from `artifacts/n48/workspace/extra_characters` in this checkout. The isolated build adds only these two packages and no extra stages.
- ROM SHA-256 `e6b7beedf9d97e8c2afe135279a79a5232f1e921922b2db6128f84a39f488d6b`.
