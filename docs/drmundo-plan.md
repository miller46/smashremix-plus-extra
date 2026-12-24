# Dr. Mundo · From the cleaver throw to the next round

**December 23 · [M09 cleaver and fire](drmundo-embers.md)** corrects the cleaver’s visible rotation and wraps three translucent flames around Mundo. A full burn costs 9%.
[Compare M08b and M09](../artifacts/drmundo/embers/M09/reel.gif) at half speed. Jack handles gameplay checks.

**December 23 · [M08b grabs and throws](drmundo-grabs.md)** includes a low catch, an inspection during the hold, a forward shove and an overhead back throw.
[Compare M07b and M08b](../artifacts/drmundo/grapple/M08b/index.html) and test immediate throws, waiting and grabbing again. Reactions and escapes remain open.

**December 23 · [M07b aerials and landings](drmundo-aerials.md)** keeps all previous attacks and fixes the recursive throw request in the single-fighter build.
[Compare all five aerials](../artifacts/drmundo/aerials/M07b/index.html) and try different landing times.

**December 23 · [M06 ground attacks](drmundo-ground.md)** includes M05 movement and M04 specials.
[Compare all 17 attacks](../artifacts/drmundo/ground/M06/index.html) with sound and contact circles.

**December 23 · [M05 movement](drmundo-movement.md)** includes the M04 specials.
[Compare the two builds](../artifacts/drmundo/movement/M05/index.html) from idle through turns, jumps, falls and landings.

December 23, 2026 · [R43 full roster](../Playtest/EXTRA29-20261222R43-BORIS-SRAM96.z64) · [Current moves](../extra_characters/DrMundo/animation_sources.json) · [Playtest notes](../CHARACTER_PRIORITIES.md#dr-mundo)

**December 23 update** · [Play M04](../artifacts/drmundo/specials/M04/ssb64asm_extra.z64) · [Review all three specials](drmundo-specials.md). M04 combines the three passes below with the final grip, knee and audio fixes. The R43 assessment and initial design notes follow.

**Keep classic Mundo. Fix Neutral B first.** A spectator should see the weight of the cleaver leave his hand and be able to follow it across the stage. Then give him a reason to chase it. He sets himself on fire to get close and, when knocked offstage, restarts his own heart to get back.

The acting idea is that Mundo is **delighted by his own terrible medicine**. His head spots the patient, his chest leads the charge and his enormous arms take a moment to catch up. Save the big jokes for the windup or the recovery. The other player needs to see the hit coming.

## What holds up in R43

| Source without the syringe | Fitted fighter |
| --- | --- |
| [Front](../artifacts/drmundo/classic-11.11/raw-review-full/without-syringe-front.png) · [Side](../artifacts/drmundo/classic-11.11/raw-review-full/without-syringe-side.png) | [Front](../artifacts/drmundo/classic-11.11/calibrated-rest-v4/rest-review/classic-fit-front.png) · [Side](../artifacts/drmundo/classic-11.11/calibrated-rest-v4/rest-review/classic-fit-side.png) |

The huge shoulders and short legs give him a top-heavy silhouette, and the wide boots make the stance believable. The white lapels frame the head, the tongue breaks the side outline and the broad blade reads even after the texture loses detail. The fitted chest is more barrel-shaped in profile. Keep it. That belly should be useful in a fight. Preserve the [classic mesh, textures and rig](../extra_characters/DrMundo/CLASSIC_SOURCE.md). Leave the modern costume aside.

All 269 package files match the [R43 workspace](../artifacts/boris-r43-dec22/workspace/extra_characters/DrMundo). The [build record](../artifacts/boris-r43-dec22/candidate/build.json) lists **Dr. Mundo 0x56**. Jack's exact earlier test build is unknown. The package has 60 custom clips alongside inherited movement and reactions. Several different attacks tell almost the same story through the body.

| R43 action samples | Offline assessment |
| --- | --- |
| [Idle](../artifacts/drmundo/classic-11.11/calibrated-rest-v4/classic-idle.sheet.png) and [run](../artifacts/drmundo/motions-20261127/v9-source-cell/native-run-side-encoded-all-frames.png) | **Needs work.** His resting silhouette is strong. In the side run the boots barely separate and the blade crowds the tongue. Check actual travel before judging foot sliding. |
| [Ground throw](../artifacts/drmundo/classic-11.11/calibrated-rest-v4/classic-ground-throw.sheet.png) and [air throw](../artifacts/drmundo/classic-11.11/calibrated-rest-v4/classic-air-throw.sheet.png) | **Needs work.** There is a readable overhead windup. Both look planted through release. The hand keeps the blade and the projectile code only sets facing. |
| [Ground](../artifacts/drmundo/classic-11.11/calibrated-rest-v4/classic-dosage-ground.sheet.png) and [air](../artifacts/drmundo/classic-11.11/calibrated-rest-v4/classic-dosage-air.sheet.png) Down B | **Needs work.** The quiet flex barely changes his silhouette. The current three-second channel heals up to 5%. At zero damage there is nothing to heal. |
| [Ground](../artifacts/drmundo/recovery/recovery-v3/mundo-usp-ground-side.sheet.png) and [air](../artifacts/drmundo/recovery/recovery-v3/mundo-usp-air-side.sheet.png) Up B, [fall](../artifacts/drmundo/exports/20261126-222233-728969/native-review/fall_special-0-side.png) and [landing](../artifacts/drmundo/recovery/recovery-v3/mundo-landing-special-side.sheet.png) | **Needs work.** He raises the blade with little visible compression. His falling pose could pass for standing. Input and ledge reach remain open. |
| [Both jabs](../artifacts/drmundo/attacks/attacks-v1/mundo-jab-chain-three-quarter.sheet.png), [down tilt](../artifacts/drmundo/attacks/attacks-v1/mundo-dtilt-side.sheet.png), [forward smash](../artifacts/drmundo/combat/combat-v3/mundo-fsmash-side.sheet.png) and [five aerials](../artifacts/drmundo/combat/combat-v3) | **Needs work.** Down tilt stays tall. Forward smash and forward air share a very similar chop. The aerials reuse the same dangling legs even when striking in opposite directions. |

This is a planning sample of 19 of 60 clips using existing source poses and exported frames. The other 41 clips, inherited actions, transitions, full-speed pacing and two-player interactions are **unreviewed** in this pass. No new build or live result.

## M01 · Infected Cleaver

1. Repeat the reported throw on Dream Land from both sides, standing and jumping. Compare the same spacing, camera and speed in R43 and M01. Follow the last frame in the hand through first flight, impact or miss, and the next input.
2. Keep the one-arm windup. Plant the lead boot, turn the ribs, lead with the elbow and snap the wrist. In the air, tuck the trailing leg and let the body recoil. On a successful launch at frame 14, show the empty hand following through and the same blade continuing from the grip. Hide only the weapon. Keep the hand intact if spawning fails.
3. Spin the broad face end over end about the blade's center. Start at one turn per 12 game frames. Keep the present path, damage, speed, shield and reflection behavior. Verify the rendered blade changes angle as it travels, including after reflection.
4. Track each Mundo separately. A 46-frame throw and a 70-frame flight allow two shots to overlap. Never restore the blade just because the pose ended or one of two shots disappeared. For a new blade attack during flight, try a deliberate draw during its windup so the swing has a visible weapon. Keep repeat inputs available. Test a miss, hit, shield, reflection, interruption, KO and two Mundos throwing together.

**First playable check.** Freeze on release, then watch at match speed. Can P2 follow one cleaver from the fist into a tumble, see the empty follow-through and tell when Mundo is armed again? Compare a quick second B and B into forward A. The [earlier hand and spin study](../artifacts/drmundo-cleaver-private-preparation-20261211-v1/HANDOFF-v1.md) is a useful starting point. It never shipped.

## M02 · Burning Agony

Replace the healing pose with the requested self-damaging fire. Mundo pounds his belly and three flames chase one another in a tilted ring around his waist. Let the back arc disappear behind his body and the front arc sweep across his belt. Keep the face, hands and nearby opponent visible.

**First tuning proposal.** Tap Down B to ignite, tap again to extinguish. Allow movement, jumping and normal attacks after a short ignition. Cap the burn at three seconds. Charge Mundo 1% on ignition and every half second while lit, up to 6%, without flinching. A flame touching P2 deals 3% with a fire sound, a brief flinch and a small outward bump. All flames share a half-second delay per opponent between hits. Start with ordinary fire contact. Keep a stronger curry-like push as an option if P2 gets trapped.

**Play it both ways.** Stand alone at 0% and watch the cost. Walk through Kirby, then try shielding, jumping out and hitting Mundo during ignition and after it. Check both ledges, early shutoff and two simultaneous rings. Clear the fire on hitstun, grab, Up B, KO and round change. A missed activation should cost something and an opponent should have a way out. If the fire hides contact or slows the N64, simplify the trails first.

Keep regeneration as a separate option after the fire test. One possibility is refunding 1% of spent health on a clean cleaver hit, never on shield or a miss. Leave M01's damage and M02's cost easy to judge independently.

## M03 · Code Purple

The [current Up B](../extra_characters/DrMundo/DrMundoRecovery.asm) has ground and air entries. It schedules a leap on frame 7 and a [hit on frames 8–17](../extra_characters/DrMundo/recovery_data.asm). First trace actual Up B from standing, jumping and falling below the ledge. Record whether it starts, how far he travels and when he can grab the edge. Repair a failed input or launch before judging the pose.

**Give Mundo his own emergency treatment.** He curls around his chest, thumps it with his free fist and springs upward on one huge heartbeat. A short green pulse marks liftoff. His shoulder punches through first, the boots trail, then his arms windmill as he realizes he has to come down. A heavy two-foot landing buckles the knees. It should work even if the cleaver is still flying.

Try a high rise with a modest steer toward the ledge, one shoulder hit on ascent and a vulnerable fall. Start from the existing travel so we can measure the difference. From the same spot below each ledge test straight up, toward stage and away, plus a platform landing, a miss and a defender waiting above. No automatic heal or armor in this trial.

## The rest of the match

| Pass | What to animate and how to judge it |
| --- | --- |
| M05 · Movement | Start with the run. Separate the boots, lower the carry and let his shoulders lag on a reversal. Give idle a curious head tilt and a heavy breath. Join all three walks, dash, brake, turns, crouch, both jumps, falls and landings. Follow two strides into a stop and straight into an attack. |
| M06 · Ground A | Lead with a probing left slap, then let the cleaver answer. Get low enough to threaten Kirby. Differentiate a quick tilt, a running shoulder check and a two-footed butcher's chop. Check both jab exits, each tilt and smash angle, charge, shield and miss recovery. |
| M07 · Aerials | Neutral air sticks the belly out. Forward air folds over a chop. Back air looks back and swings the free arm. Up air reaches past the hair. Down air pulls the knees up clear of the plunging blade. Match contact to each silhouette and check all five early and late landings, Z-cancels and return to control. |
| M08 · Grabs and reactions | Examine the patient at arm's length, shove them away or toss them over the shoulder. Review both actors on miss, catch, hold, escape and both releases with short and tall opponents. Check shield, evade, hurt, tumble, tech, get-up, ledge, item use, KO and respawn. |
| M09 · Presentation | Carry the gag from selection through entrance, taunt, victory, defeat and a rematch. Try checking his own pulse, looking puzzled, then celebrating. Check name, portrait, HUD, costumes, announcer and the currently muted fighter sounds against the roster. |

Finish each pass with a playable checkpoint before starting the next. Keep one owner for the scene, rig, profile, bindings and matched exports. Compare each change with the last delivered build at match scale and normal speed, then inspect the source and exported frames where they disagree. Record action and transition coverage, open problems and the next two-controller check. Give Jack the exact ROM and its own fighter ID. Keep offline checks, Jack's Project64 results and N64 results separate. R43 remains the full-roster pick while M04 awaits live play.
