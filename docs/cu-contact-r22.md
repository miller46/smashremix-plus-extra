# Cú’s spear at close range · R22

[Play the full roster](../Playtest/EXTRA29-20261216R22-CU-CONTACT-SRAM96.z64) · [R21 vs R22 hitboxes](../artifacts/cu-r22/review/R22-Contact.png) · [Damage tests](../artifacts/cu-r22/candidate/contact.json)

Pick **Cú Chulainn 0x54**. Bomberman stays at **0x4F**. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**.

## What to try

Walk into a standing opponent, stop and tap B. Repeat with a charge past the spark. Then take a step back after each thrust until only the spearhead connects. Try both directions, a short hop and a smaller opponent. Each release should hit a given opponent once. The values below assume a fresh move.

| Neutral B | Close or shaft | Spearhead | Active release ticks |
| --- | ---: | ---: | --- |
| Tap | 7% | 12% | 4–6 |
| Charged | 8% | 16% | 6–10 |

## What changed

Jack reported seeing the spear pass through nearby opponents. R21 put every damage zone ahead of the right hand. On the first grounded active frame the nearest zone began about 308 units forward on tap and 415 on charge. That left a gap where the grip and rear shaft were visible. R22 redistributes the three weaker zones along the weapon and brings the inner ones closer to the opponent’s plane. The nearest edges now project about 11 and 21 units forward. These are side projections at the default size. Actual contact also depends on depth and the opponent’s pose.

The tip retains priority and all four zones share one hit record. Attack timing, damage values, knockback, charge logic, animation, magic and the other specials are unchanged. The [same-scale comparison](../artifacts/cu-r22/review/R22-Contact.png) shows the first active pose for each release. The white box represents the same test target in both builds. The new inner zone covers the grip while the spearhead stays in place.

## Verification and limits

- The compiled contact test put one normal target box 120 units in front of Cú at height 320, centered on the combat plane. The half extents were 45, 75 and 60. R21 missed all 32 samples. R22 hit all 32. Each sample starts fresh, covering every active frame, both directions and both grounded and airborne versions.
- All 184 R22 cases passed. The checks also cover a closer airborne target, a lower target, intermediate distances, tip priority, overlapping zones and misses behind, above and beyond the strike. Repeating the native search against the same target produced a single damage entry. The tests execute the game’s hitbox commands, transforms, collision, damage queue, hit log and player statistics. The fixture supplies the model setup, decoded hand pose, a stationary target with stock attributes, fresh damage and audio boundaries. The test measures each frame independently of swept motion.
- [Full verification](../artifacts/cu-r22/candidate/qualification.json) matched the R21 ROM outside the center and radius fields of six shaft hitboxes and checked the same header separately. All 8,357 File resources, 22 Cú animations, 199 Bomberman motions and active spear-tip paths match. The scoped and full builds each passed 14 specials tests. The full build passed boot prerequisites, allocation checks for 126 fighters, 23 Bomberman callback tests, the translation guard and 79 regression tests.
- Controller feel, moving opponents, crouching, shields, moving platforms, actual matches and hardware remain untested here. The earlier Down B slope and ledge playtest stays open. No other motion received a new animation review.

## Source

The checkpoint on `codex/cu-chulainn-r22` builds on `306d4674`. The matched local workspace is `artifacts/cu-r22/workspace`. The full ROM SHA-256 is `c0ac35bcc3f0e0aa92a2f6d4defef51b81be28eb5b991cdcc8b9f4888b092a4b`.

The generator in `scripts/cu_chulainn/ulster_gear.py` supplies both the Blender exporter and the motion-preserving script rebuild. The scripts in `scripts/cu_chulainn/r22` use the frozen R21 workspace, its full candidate and the Bomberman R17 receipts. Preserve the existing evidence and use a fresh artifact destination. Under the locked interpreter and a single heavy-resource lease per job, run `stage.py`, `package.py`, `build.py scoped candidate` and `verify.py`.
