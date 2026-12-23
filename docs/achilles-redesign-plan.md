# Achilles · Composure and wrath

December 22, 2026 · Design proposal · [R43 comparison build](boris-r43.md) · [Jack’s playtest notes](../CHARACTER_PRIORITIES.md#achilles)

**At the start of a stock you see his shield first. By the end you see his face first.** Achilles begins with his eyes just over the rim, measuring the distance. Hurt him enough and he pulls the shield back to his hip, lifts his rear heel and leans so far forward you can tell who he’s coming for. Now his hardest hits are a real threat and one good hit can send him offstage.

![Original concept sketch of Achilles watching over his shield, then driving forward past it as the crest and bronze turn red](../artifacts/achilles/redesign/composure-and-wrath.png)

The [concept sketch](../artifacts/achilles/redesign/composure-and-wrath.png) shows the extreme of a stride on the right. Ease back from that lean for a sustainable angry idle. Model the shield strapped to the left forearm and the spear in the right hand. Check the attachments from both sides since the sketch hides the shield arm.

## What makes him Achilles

Give him a runner’s legs, a strong jaw visible between bronze cheek guards, blond curls, a high ivory crest and a short split navy skirt. His broad shield carries a gold sun over one ivory wave. Use that emblem on the HUD and the helmet profile for the stock icon. The dense decoration on the shield in [Iliad XVIII](https://classics.mit.edu/Homer/iliad.18.xviii.html) becomes two shapes you can read across the room.

[Cú’s rhythm](cu-rising-spear-r37.md) is to keep the other player at spear range with repeated stabs. He can hold a level thrust and [throw his head back in delight](cu-hero-light-r36.md). Let them share the pleasure of landing a perfectly spaced point. Give Achilles the thrill of **catching someone who thought they’d escaped**. He sprints, plants hard, knocks them away with the shield and chases the landing with one spear strike. Jump the strike or bait the plant and there’s time to hit him back.

The quieter side is grief. On select he touches his brow to the shield rim and takes one slow breath. His taunt exposes his chest and dares you to come closer. In one victory he starts to raise the spear, stops, lowers it and rests his brow against the rim again. Think of [Achilles remembering Patroclus with Priam](https://classics.mit.edu/Homer/iliad.24.xxiv.html). That’s enough duality for the first pass. He never needs a second meter or a stance button.

## Rage that both players can read

Use Achilles’ **current percentage**. [R43](../scripts/achilles/signature_data.py) uses 50, 100 and 150% with three fixed red tints. Try bringing each increase forward so the final stage gets play before a KO. Keep R43’s multipliers as the first comparison. These breakpoints are tuning proposals.

| His damage | Direct hits and throws | What the other player sees and hears |
| --- | --- | --- |
| 0–39% | ×1.00 | Ivory crest, bright bronze, eyes over the rim. The spear rides diagonally as he breathes. |
| 40–79% | ×1.10 | Red spreads from the root of the crest. His shield hand tightens on a slow pulse along the rim. |
| 80–119% | ×1.20 | The crest is mostly red. His brow drops, shield opens, spear levels at his belt. A double pulse follows a sharper breath. |
| 120% and up | ×1.30 | Scarlet crest and deep red bronze. His shoulder leads the shield. A single ragged cry on crossing into wrath, then short hard breaths. |

Pulse the metal gently with his breath. Leave the costume panels, shield face and silver point legible, including on a red costume. Keep the colour change visible while running or airborne. Use the two main body poses for the first prototype. Test the smaller changes at the middle tiers before investing in more clips.

Apply the bonus once, before stale moves reduce damage. A fresh 10% hit should show 10, 11, 12 and 13%. Check rounding on weak attacks and actual launches on heavy ones. Keep movement speed, timing, protection, recovery distance and attack reach consistent across tiers. No extra launch multiplier. Healing lowers rage, a new stock starts calm, and damage flashes and invincibility take visual priority.

## What to press

| Input | Proposed payoff |
| --- | --- |
| A, A | A short shield check pushes a close opponent into a low spear follow-up. Stop after the check to chase a retreat. Two deliberate beats. |
| Tilts and dash A | Angle the forward tilt to fence at three heights. Scoop a jumper with up tilt or sweep the ankle with down tilt. Running A carries a shoulder-driven shield bash into a planted stop. |
| Smashes | Forward drives a long straight thrust from the hip. Up punches the rim overhead. Down scythes the point ahead and the butt behind. A missed commitment leaves his weight on the lead foot. |
| In the air | Neutral swings the shield across his chest. Forward stabs down and out at a fleeing target. Back strikes with the butt, up spears through a platform, down drives the point below his feet. Give each its own landing. |
| Grab and throws | Catch with the shield arm, shove forward with the rim or pivot and sling behind. Track the other fighter through release. |
| **Neutral B** | Tap for a quick overhand stab. Hold to draw the spear **above his ear**, point aimed down. A silver glint and rising metal note telegraph the release. At full charge he drives off the back foot and drops the point over the rim with one long step. Roll behind him and punish the miss. |
| **Down B** | Even in wrath, he takes one controlled breath, plants wide and slams the shield squarely in front. Reflect a projectile with a bronze crack and a whole-body recoil. A melee hit can still beat him. |
| **Up B** | Spring diagonally up behind the shield, leading with the rim and tucking the trailing knee. Start by reaching a ledge the old rising spear just misses. Test attack strength separately. Give the fall and heavy landing their own poses. |

Keep the first B comparison at [12 ticks of windup, 30 and 60 held ticks](../extra_characters/Achilles/moves_data.asm) with automatic release at full charge. Test tap, partial and full against the same target before extending the hold or increasing power. In the air, carry the overhand arc through descent without a second jump. Reserve red for rage and the high spear for charge. Down B brings the shield back in front without spending rage.

## Build order

1. **Prove the silhouette.** Start from the [matched R43 workspace](../artifacts/boris-r43-dec22/workspace/). Preserve the old package and [original source](../extra_characters/Achilles/SOURCE_LICENSE.txt) for comparison. Both weapons stand out in the old [front view](../artifacts/achilles/signatures/source-review/front.png) and almost disappear in the [side view](../artifacts/achilles/identity-20261128/packed-v2/achilles-idle-native-side.sheet.png). Author a new body, textures, equipment and poses in an editable scene. Check the native rig, hand attachments, joints and packed cost early. Line up old Achilles, new Achilles and Cú at one camera scale, both ways. Show calm, wrath, B held and Down B in colour and grayscale.
2. **Make the first two-player build about rage.** Bind selection, breathing guard, walk, sprint, reverse, jump, fall, landing, shield check and spear follow-up. Use [Boris’s weapon clearance checks](boris-r43.md) and the [ninja profile study](ninja-body-study.md) through each transition. Fit damage and shield reactions too. Export the model, actions and move data together. Identify any temporary motions. Confirm one Achilles can change colour and hit harder without changing the other.
3. **Finish the fight.** Build all three specials on ground and in air, then the remaining attacks, grabs and throws. Match contact to the new equipment from touching through just past the point against Kirby, Mario and DK. Compare full B at zero and maximum rage, including the old 20% tip reaching 26% before staling. Check misses, interruptions, reflection overload, platform edges, ledge recovery and the first frame back in control.
4. **Carry him into the next round.** Finish costumes, labels, portrait, calls, entrance, taunt and results. Watch complete actions in both directions at game speed, including hurt, ledge, KO, respawn and rematch. Record unreviewed moves. Check two-player colours, drawing cleanup, Tag Team swaps and memory before full-roster promotion. Hand off the exact ROM, build-reported ID, hash and comparisons. Keep offline checks separate from Jack’s Project64 and N64 results.

**First match on Dream Land.** Pick two Achilles costumes. Damage just one and have the other player call out when he looks dangerous with the HUD covered. Trade the same fresh hit, lose a stock and check the reset. Once specials are ready, ask the other player to call out an angry idle versus a held B. Then swap one player to Cú. Try to catch his retreat after the last jab.

Planning and reference review only. R43 remains the full-roster pick. No new model, motion, balance change or ROM has been tested.
