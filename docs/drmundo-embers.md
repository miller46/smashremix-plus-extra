# M09 · The spinning cleaver and Burning Agony

December 23, 2026 · [Play M09](../artifacts/drmundo/embers/M09/ssb64asm_extra.z64) · [Compare M08b and M09](../artifacts/drmundo/embers/M09/index.html) · [Half-speed comparison](../artifacts/drmundo/embers/M09/reel.gif) · [Both directions](../artifacts/drmundo/embers/M09/compare.png)

Pick **Dr. Mundo 0x4D** with a **separate 32 KB SRAM save**. This single-fighter build includes [M08b’s grabs and throws](drmundo-grabs.md). [R44](throws-r44.md) stays the daily full roster.

### Infected Cleaver

Jack saw a stationary cleaver in flight. M08b was incrementing the scale transform pointer at +0x3C. The old preview animated a separate angle, and the old check watched the same incorrect location. The weapon’s transform uses Euler angles at +0x30, +0x34 and +0x38. M09 writes roll to +0x38 and mirrors the blade about Y for a leftward throw. The new check watches all three rendered angles and guards the scale pointer.

The windup and frame 14 release carry over. The blade leaves the hand at a three-degree angle fitted to the grip, turns end over end every 18 frames and rocks up to nine degrees over a separate 16-frame cycle. The projectile still deals 10%, travels 65 units per tick and lasts up to 70 ticks.

### Burning Agony

Three flames orbit in 36 ticks. Feathered edges fade from the bright centers through amber, red and violet. Each flame has a bending tip, a shorter side flame, two rising sparks and a cooling wake. The back arc fades behind Mundo’s waist. Translucent triangles compare depth without writing it, and the near arc now reaches past his cleaver arm. One attack still covers the whole effect.

**Mundo pays 9% for a full three seconds.** He pays 1% on ignition, then 1% every 20 ticks through tick 160. Switching off early stops further charges. Opponents still take 3% per hit with a separate 30-tick cooldown. The radius, knockback and cancellation rules carry over.

### Review and limits

| M09 coverage | Verdict |
| --- | --- |
| Neutral B release and flight | Acceptable offline. The handle changes sides clearly as the blade tumbles. The two throw poses share the same release angle. The comparison uses [compiled angles](../artifacts/drmundo/embers/M09/rotation.json). |
| Down B ignition and orbit | Acceptable offline. The first revision disappeared into his glove on the near pass. The deeper orbit brings the fire back into view. Check actual depth and brightness in a match. |
| Other actions | Unreviewed for acting in M09. The scene, mesh, motion bank and other moves are unchanged. |

The preview reconstructs Jack’s report of the old ring drawing in front. Both versions use the same camera scale. The images are offline renders. Jack handles gameplay, including emulator and hardware checks. No matches were run.

[Build receipt](../artifacts/drmundo/embers/M09/build.json) · [Boot checks](../artifacts/drmundo/embers/M09/boot.json) · [Effect checks](../artifacts/drmundo/embers/M09/checks.json) · [Throw recursion guard](../artifacts/drmundo/embers/M09/grab-dispatch.json)

The private build reused M08b’s successful append. Only three assembly includes and two metadata files changed. The [effect generator](../scripts/drmundo/specials/embers.py) and [ROM decoder](../scripts/drmundo/specials/verify_fx.py) cover all 12 fire display lists. For a fresh scoped build use `./scripts/build-drmundo.ps1` with the locked environment.
