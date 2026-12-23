# Achilles A03 · The three specials

December 22, 2026 · [Test ROM](../artifacts/achilles/redesign/specials/A03/ssb64asm_extra.z64) · [Interactive preview](../artifacts/achilles/redesign/specials/index.html) · [Compare A02 and A03](../artifacts/achilles/redesign/specials/comparison.png) · [Blender scene](../artifacts/achilles/redesign/specials/workspace/extra_characters/Achilles/achilles.blend)

Choose **Achilles 0x4D**. This build adds him alone to the Remix base roster. Use a separate 32 KB SRAM save. The full-roster R43 pick and its 96 KB save stay separate.

![Pelian Rush, Bronze Reversal and Skybreaker at half speed](../artifacts/achilles/redesign/specials/specials.gif)

The design ties his speed to how he fights. He chases a retreat, turns a reflected shot into an immediate attack and can take a swing at someone guarding the ledge. He keeps both weapons throughout. Missing the big thrust or committing to recovery gives the other player time to answer.

## One match to try

1. Face a projectile user. Tap B, release after the chime, then hold until Achilles commits. Try a full charge just outside reach. Can the other player jump over the point and punish him on a miss? Try catching a low recovery with only the very end of the spear from above.
2. Use Down B up close, then against a shot from a few steps away. The first should pop the opponent up. The second should send the projectile back and trigger one thrust. A normal punch can still beat the shield check.
3. Recover from the same spot three times. Hold back, release the stick, then hold forward as he launches. Test a low ledge, a platform landing and an opponent over the shield. Check whether the scoop feeds the rising point too reliably or drops the opponent too soon.
4. Pick two Achilles at different percents. Check the tint, damage, normal hit flashes and frame rate. Confirm a KO clears the boost and a second round starts cleanly.

## Moves and timing

The table uses motion ticks at 60 Hz, counting from zero. Damage is for a fresh hit at zero rage. Contact windows include the last tick listed. Spear values give the point first and shaft second.

| Input | What happens | Active ticks | Base damage |
| --- | --- | --- | --- |
| **B · Pelian Rush** | Snap the arm over the helmet and take a short step | Release 3–5 | 10 / 6 |
| Release after the chime | Push farther off the rear foot | Release 3–6 | 16 / 10 |
| Hold to full | Commit to a low, long lunge. Only the full aerial point spikes at 275° | Release 4–8 | 23 / 14 |
| **Down B · Bronze Reversal** | Strike with the rim and reflect projectiles on ticks 2–12 | Bash 4–6 | 6 |
| Successful reflection | Immediately step in and thrust upward. The first four riposte ticks retain reflection. Further returns cannot restart the attack | Riposte 5–8 | 15 / 10 |
| **Up B · Skybreaker** | Dip below the shield, lift with its rim and spring up on tick 5 | Scoop 4–6 | 4 |
| Rising point | Reach overhead, trail the shield and fall helpless after the 38-tick action | Spear 8–14 | 13 / 9 |

A five-tick draw remembers a quick release. The first hit can come on tick 8. Hold for another 12 ticks to reach the middle release or 25 to fire automatically. The three releases last 19, 23 and 28 ticks and travel 144, 336 and 576 units on level ground. Leaving the floor cuts the forward push. Air versions keep gravity and drift. A missed bash lasts 25 ticks. A riposte lasts 21 ticks.

Skybreaker reads the stick relative to facing at launch. Continuing to hold the stick affects air drift. The scoop and point have separate hit windows. A successful two-hit connection depends on the opponent. Landing uses the native special landing entry and clears stale interrupt permission.

| Held stick in clear air | Peak rise through tick 37 | Horizontal travel by tick 37 |
| --- | ---: | ---: |
| A02 centered | 500 | 342 |
| A03 back | 1,095 | −649 |
| A03 centered | 948 | 917 |
| A03 forward | 769 | 1,274 |

These [flight samples](../artifacts/achilles/redesign/specials/A03/flight.json) are rounded native units from running each ROM’s launch, gravity and drift with stick samples of −60, 0 or +60 in both directions. Terrain, ledges and opponents are absent.

**Rage** adds 0.25% of base power per point of Achilles’ own damage. It caps at +30% at 120 damage. Round up once before normal staling on direct hits and throws. A fresh full point goes from 23 to 30. The red pulse gets stronger continuously and its period shortens from 64 ticks to 32 at 40 damage and 16 at 85. The effect belongs to the individual actor and yields to native flashes.

## Review of A03

[Weapon side](../artifacts/achilles/redesign/specials/spear.png) · [Shield side](../artifacts/achilles/redesign/specials/shield.png) · [Motion comparison](../artifacts/achilles/redesign/specials/comparison.png) · [Source and export comparison](../artifacts/achilles/redesign/specials/parity.json)

The local player ran all 16 combinations at 1×, twice for full charge and all recovery paths. Frame strips, close views, both facings and the same-scale A02 comparison informed this offline review. The preview follows the actor. The projectile, lighting, trail, particles, air positioning outside the sampled launch and the time to touch down are illustrations. The player is silent.

| Changed actions | Artistic verdict |
| --- | --- |
| Ground and air draw, hold and three releases, 10 clips | The high elbow separates the windup from normal guard. The long low follow-through and downward air point read clearly. The difference between tap and middle release is subtler from the shield side. Check the step against a fixed stage and the charge cue in play. |
| Ground and air shield check and riposte, 4 clips | The extended rim holds a clear line while the spear waits overhead. Pulling the shield across the chest makes room for the return stab. The far arm briefly disappears behind the disc. Actual projectile contact and a second actor still need review. |
| Ground and air ascent, 2 clips | The low scoop, lifted knee and vertical thrust give the rise a readable sequence. The point rolls back into the existing helpless pose. Judge the landing and whether the two hits connect against real platforms and opponents. |

The other 48 motions match A02 byte for byte. [Movement review](achilles-motion-a02.md) covers the earlier pass. Normals, grabs, throws, hurt and ledge reactions, entrances, selection and results acting were outside this review. Jack’s emulator, two-player and hardware checks remain open.

## Evidence and source

The [build receipt](../artifacts/achilles/redesign/specials/A03/build.json) identifies the package and ROM. The SHA-256 is `17055c29fb53e2c68591e5e2f89a1c76f2761270a3720ef90fc7aa3d388c3c09`. Branch `codex/achilles-a03` preserves the 108 matched package files on the A02 checkpoint. Keep the scene, rig, profile, bindings, model and actions together.

- The reopened scene exported the same 64 payloads a second time. Special clips stayed within 2.2 native units per axis of their authored samples. The body, weapon geometry and normal attacks match A02.
- The ROM passed [boot prerequisites](../artifacts/achilles/redesign/specials/A03/boot.json), [allocation](../artifacts/achilles/redesign/specials/A03/heap.json), all motion payload checks and [21 movement routes](../artifacts/achilles/redesign/specials/A03/routes.json).
- [Compiled checks](../artifacts/achilles/redesign/specials/A03/specials.json) exercised the 16 action, command and callback combinations, release thresholds, both facings, floor loss, reflection ownership and overload, interruption, recovery, landing and rage. The damage test covered 123 percentages and ten base powers. Sound and graphics requests were captured at their engine boundary. Actual playback and game balance need live testing.

For regeneration use a fresh output location in a checkout with the frozen R43 and [A02 inputs](achilles-motion-a02.md). The scripts in [scripts/achilles/specials](../scripts/achilles/specials) expect those local artifacts. Run each step individually under `scripts/heavy_resource.py` with the locked Python environment. Stage with `setup_pass.py stage`, bake and export with Blender 5.2 in background mode using two threads and `animate.py`, then run `install.py` and `setup_pass.py A03`. Use `animate.py -- repeat` in Blender to verify re-export. Run `runtime_check.py A03 verify`, `travel.py A03`, `review_specials.py`, Node with `playback.cjs --play --film` and finally `film.py` for the loop.
