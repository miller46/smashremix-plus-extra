# Cú Chulainn · The Hound of Ulster

December 18, 2026 · [R35 full roster](../Playtest/EXTRA29-20261218R35-CU-HOUND-SRAM96.z64) · [Watch the wolf](../artifacts/cu-r35/review/hound.gif) · [Watch with sound](../artifacts/cu-r35/review/Riastrad-R35.avi)

Pick **Cú 0x54**. The ROM keeps the R34 roster, Jack Skellington’s movement and the same SRAM96 layout. The first test is rapid A against Sonic, matching the reported crash.

## Try this in a match

1. Tap A once and twice, then mash for ten seconds. Stop on different beats. Try hitting Sonic, missing, turning, shielding afterwards and pressing A again. Check that the last stab finishes cleanly. Avoid the old builds for mash testing.
2. Put Mario at center on Dream Land. Hold B through the spark and release at close range. Repeat with the tip, then try a tap. Compare to Falcon Punch on the same target. Try the airborne thrust too.
3. Taunt in both directions. The new wolf should read as a confident, playful hound. Check the call against the match audio, then interrupt the taunt with a grab or hit.

## What Jack saw and what changed

**Repeated neutral A.** Jack’s screenshot showed thread 5 taking a TLB exception on a load at PC 800D8C58, virtual address 0000001C. With the translation joint absent, the old rapid stabs and finisher entered a routine that loaded a coordinate at offset 0x1C from a null pointer. An existing guard skipped the first read. The next read still failed. The old input test followed the sequence but missed this physics step.

The [R32 control](../artifacts/cu-r35/physics-prior.json) reproduced that exact PC and address on all 24 rapid-phase trials. The equivalent R34 action rows and routine match. R35 gives all three phases the stationary physics used by Cú’s two ordinary jabs. No changes to shared physics, input buffering, damage, alternating cadence or finisher timing.

R35 passed the same 40 physics trials per build across both facings and all four ports. A separate input replay ran 20 patterns per build, including a ten-second sequence of 151 A presses at four-tick intervals facing each way. Both sustained sequences reached the finisher at tick 611 and idle at tick 619. The fixture now runs the actual physics callback every tick.

[Single-fighter physics](../artifacts/cu-r35/physics-scoped.json) · [Full-roster physics](../artifacts/cu-r35/physics-candidate.json) · [Rapid jab input sequences](../artifacts/cu-r35/candidate/chain.json)

**Neutral B.** The earlier 75% estimate applied only to the narrow tip. At typical close and medium spacing the game picked an 8% shaft hit. The charged thrust now has Falcon Punch’s 120 growth on all four boxes. Its base knockback of 48 exceeds both the grounded punch’s 30 and the aerial punch’s 40. The spear still launches at 35 degrees.

| Fresh contact | R34 damage | R35 damage | R34 Mario projection | R35 Mario projection |
| --- | ---: | ---: | ---: | ---: |
| Charged shaft | 8% | 26% | 162% | 28% |
| Charged tip | 16% | 28% | 75% | 22% |
| Tap shaft | 7% | 15% | 307% | 81% |
| Tap tip | 12% | 17% | 146% | 69% |

At 75% on Mario, raw knockback rose from 134.1 to 307.2 on the charged shaft and from 196.0 to 329.2 on the charged tip. The strongest ground and air Falcon Punch hits in the same ROM gave 289.2 and 299.2. That comparison is before applying the launch angle.

The last two columns give the estimated starting damage where Mario first crosses the side boundary during hitstun, with a fresh hit, 100% knockback and no steering or intervening terrain. Actual KOs depend on position, movement and the stage. [Launch calculations](../artifacts/cu-r35/candidate/launch.json) · [Falcon Punch comparison](../artifacts/cu-r35/candidate/punch.json) · [Contact probes](../artifacts/cu-r35/candidate/contact.json)

**Ríastrad.** Jack found the old face unsettling. I removed the fangs, distorted eyes and stretched jaw. Cú now has a blue-grey coat, upright ears, a pale muzzle, matching eyes with red accents and a tuft of gold. The shield, spear and red cape remain. The Irish call “Scaoil an cú!” (“Unleash the hound!”) and one-second transformation still end as he settles into guard. The form is cosmetic.

[New form from three angles](../artifacts/cu-r35/review/roar.png) · [Frame viewer](../artifacts/cu-r35/review/index.html) · [Side-by-side stills including the old face](../artifacts/cu-r35/review/comparison.png)

## Offline evidence and limits

The [saved Blender taunt](../artifacts/cu-r35/replay.json) re-exported byte for byte. All 48 movement clips are unchanged. The wolf replaces the temporary upper-body drawings. The larger, upright ears and contrasting nose make the silhouette readable on the spear side. The shield side shows the face most clearly on the second beat of the turn. No teeth, stretched jaw or mismatched eyes remain. The still comparison uses the same camera and scale as R34. The loop and video show only the new wolf.

The offline checks cover both builds, the edited attack commands, 184 spear contact cases, character drawing and voice interruptions. The full roster checks include the R34 movement update, 81 regression tests and offline boot. The acting review covers the changed taunt appearance and transitions. I did not re-review the unchanged animation library for artistic quality.

[Qualification](../artifacts/cu-r35/candidate/qualification.json) · [Roster tests](../artifacts/cu-r35/candidate/regressions.log) · [Two-player drawing](../artifacts/cu-r35/candidate/riastrad.json) · [Voice and interrupts](../artifacts/cu-r35/candidate/taunt-audio.json)

The checks execute compiled code with supplied controller edges, actor setup, motion clocks, stage and contact conditions. They do not replace a live match with Sonic, a controller, the game camera and sound mixer. Project64 and N64 results are still open.

[Matched source](../artifacts/cu-r35/workspace/extra_characters/CuChulainn/) · [Recipes and checks](../artifacts/cu-r35/workspace/scripts/cu_chulainn/r35/) · [Source checkpoint](../artifacts/cu-r35/checkpoint.json)

Branch **codex/cu-chulainn-r35** over **codex/skellington-r34**. With the matched R34 and earlier comparison artifacts available, stage the branch recipe with the locked interpreter. Use the staged build script for the scoped and full builds, then the staged verification script, all from the checkout root under the shared heavy job wrapper.

Full ROM SHA-256 is `c18d4150faa6fcd80029cc4b7a84eb77c4275034d4a87ec34278a978cd723965`.
