# Dr. Mundo M07b · Flying doctor

December 23, 2026 · [Play M07b](../artifacts/drmundo/aerials/M07b/ssb64asm_extra.z64) · [Compare M06 and M07b](../artifacts/drmundo/aerials/M07b/index.html) · [Half-speed replay](../artifacts/drmundo/aerials/M07b/reel.gif) · [Key poses](../artifacts/drmundo/aerials/M07b/overview.png)

Pick **Dr. Mundo 0x4D** with a **separate 32 KB SRAM save**. M07b includes the [ground attacks](drmundo-ground.md), [movement](drmundo-movement.md) and [specials](drmundo-specials.md). It fixes a throw freeze found during the aerial pass. **Avoid throws with Mundo in M06, the first M07 and R43.** [R43](../Playtest/README.md) remains the daily full roster.

## One match

1. On Dream Land, jump into neutral A next to Kirby. Try the forward chop against a shield, then miss. Watch when the next jump or shield comes out.
2. Put Kirby behind Mundo and try a point-blank back air and one at arm’s length. Turn around and repeat. Hit up through a platform and see whether the blade catches a target just behind his head.
3. Spike offstage, then try the same move above the floor. Compare an early landing, a fast fall through the hit, a late landing and Z just before touchdown. The steel clang belongs to the full landing. The landing itself deals no damage.
4. Try throwing a cleaver and going straight into an aerial. Repeat with the fire running. Check the sound mix and whether the blade is back when the aerial starts.
5. In **M07b**, grab, throw forward, grab again and throw backward. Repeat facing the other way. Watch the release, then move both players.

**Project64 and N64 play are open.** Check practical reach, shield response, hitstop, ledges, effect placement, the first input after landing and the two-player throw retest. Early and late cuts into the same landing can look abrupt, particularly from the overhead windup. Down air reaches below the boots and can cross the floor before the game declares touchdown. Watch that edge near platforms.

## Motion review

Reviewed the five air strikes and five dedicated landings at equal camera scale against M06. Reviewed the other jump, fall and generic landing clips only at the joins. The other 57 custom clips and inherited bank did not get a new acting pass. Ranges below include the last tick. The full landing column gives the eligible air ticks without a successful Z-cancel, then the landing duration.

| Attack | Active ticks and damage | Full landing | Offline verdict |
| --- | --- | --- | --- |
| Neutral | 7–13 · 10% blade or 7% torso | 4–28 · 12 ticks | Reads well. He scrunches up and leads with his gut. The boots land, then the belly rebounds into a quick pat. The two contacts share one victim record. |
| Forward | 11–16 · 13% | 5–31 · 16 ticks | Reads well. The left arm picks the spot. A big overhead cut pulls the shoulder across both planted boots. The final pass trimmed the reach and gave the windup an extra tick to clear the head. |
| Back | 10–15 · 12% | 5–31 · 16 ticks | Reads well. He checks over his shoulder and kicks forward to counterbalance the rear swat. He keeps looking back after landing. The hand reaches considerably farther behind him than in M06. |
| Up | 7–12 · 11% | 4–26 · 12 ticks | Reads well. Heaves the blade above his hair, then tries to grab the sky. On landing the elbow gives way while he’s still looking up. |
| Down | 13–18 · 14%, 270° | 6–34 · 20 ticks | Strongest landing. Both boots trail clear of the spike after a silhouette correction. He sinks twice to yank the cleaver free. The edge stops about nine model units above the floor at its lowest point. |

M06 froze each striking joint through contact. The new [measured paths](../artifacts/drmundo/aerials/M07b/geometry.json) travel 252, 401, 499, 695 and 243 model units respectively during the active windows. Damage, launch data, local hitboxes, active windows and lag clocks are unchanged. The moving joints change effective coverage. All five dedicated landings end exactly at idle. The aerials meet ordinary fall within half a model unit. Double-jump fall has a different pose, so check that handoff in motion.

## What the checks cover

- The [viewer](../artifacts/drmundo/aerials/M07b/index.html) uses decoded motion and the fitted mesh. Select **Finish in air** to see recoveries or drag **Land after** to inspect interruptions. **Contact** projects the hitboxes and **Sound on** previews the swing, belly, boot and steel cues. Floor travel is illustrative. Dust, blade glints, the small down-air landing shake, hitstop and the final mix need a match. [Playback](../artifacts/drmundo/aerials/M07b/playback.json) sampled both versions at 1,512 timeline positions across 20 sequences in both directions. Display refresh can skip frames. Pause and step for individual poses. Also checked the [front](../artifacts/drmundo/aerials/M07b/front.png) and [opposite side](../artifacts/drmundo/aerials/M07b/reverse.png).
- The [compiled action rows](../artifacts/drmundo/aerials/M07b/air.json) and [native checks](../artifacts/drmundo/aerials/M07b/native.json) cover 30 stick cases, 10 interruptions, 30 unbuffered exits and 753 airborne, landing and cancel cases. Tests step the game’s command parser and landing decision with supplied terrain results, input, clock, sound and graphics services. They check the Z age 10/11 boundary, fast falls, jump reset, hit clearing, idle and both return-to-fall requests. No down-air bounce.
- The [76 contact samples](../artifacts/drmundo/aerials/M07b/contacts.json) use the native point transform with decoded joint matrices. All active volumes contain their intended fitted surfaces with at least 3.27 model units to spare. All ten attack entries restored the blade from an empty grip across the two facings.
- The [throw audit](throw-audit.md) caught recursive throw requests in the initial M07 candidate. M07b moves Mundo’s hold input handler from the exit slot to the input slot in the fighter source. It preserves the ten clips and all sound and move data from M07. The [retest](../artifacts/drmundo/aerials/M07b/hold.json) found one request for each of four direction and facing combinations. [Separate release checks](../artifacts/drmundo/aerials/M07b/release.json) cover the handoff, damage once, release clocks, takeover and KO.
- [Reopening the Blender scene](../artifacts/drmundo/aerials/M07b/reexport.log) reproduced all ten new clips and 46 earlier ones. [All 67 custom payloads](../artifacts/drmundo/aerials/M07b/checks.json), [ground data](../artifacts/drmundo/aerials/M07b/ground.json), [movement bindings](../artifacts/drmundo/aerials/M07b/movement.json), [boot](../artifacts/drmundo/aerials/M07b/boot.json) and [motion memory](../artifacts/drmundo/aerials/M07b/heap.json) passed offline. The [receipt](../artifacts/drmundo/aerials/M07b/build.json) covers 288 files. Use `./scripts/build-drmundo.ps1` in the locked environment for another single-fighter build. The [aerial scripts](../scripts/drmundo/aerials) retain the motion, comparison and validation work.
