# Achilles · Swift-footed and furious

December 22, 2026 · Revised design proposal · [R43 comparison build](boris-r43.md) · [Earlier playtest notes](../CHARACTER_PRIORITIES.md#achilles)

**Give him the fastest first step on the roster.** He’s already furious at 0%. Knock someone off a platform and he should be waiting for them where they land. The more damage he takes, the redder he gets and the harder he hits. He has the same equipment and speed the whole stock.

![Two equipment studies of Achilles sprinting at full rage, with a shield on the left and both hands on the spear on the right](../artifacts/achilles/redesign/achilles-pursuit.png)

[Full-size concept art](../artifacts/achilles/redesign/achilles-pursuit.png) · Both drawings show the same moment in a chase. Pick one kit for the entire match. The choice is still open.

## Which Achilles?

**I’d keep the shield and lead with it.** In [Iliad XXII](https://classics.mit.edu/Homer/iliad.22.xxii.html), Achilles races after Hector, cuts him off when he makes for the gates, turns aside his spear with the shield, then rushes straight at him in a fury with the shield in front of his chest. That last charge is the pose. The rim gets there a fraction before the point.

[Book XIX](https://classics.mit.edu/Homer/iliad.19.xix.html) gives us greaves, a breastplate, a bronze sword, a great shining shield, a gold-plumed helmet and the heavy ash spear of Peleus. The armour feels almost weightless to him. The [Warrior Krater from Mycenae](https://www.namuseum.gr/en/monthly_artefact/the-face-of-farewell/) shows [helmeted spearmen carrying shields](https://gcc.glendale.edu/ceramics/mycenaeanwarriorkrater.html). It gives us a period reference for the equipment. Achilles’ exact appearance is unknown.

For the game, give him a runner’s build, bright bronze, an open face with clenched teeth, a windblown gold crest that goes scarlet and a short navy kilt. Leave the sword out of the fighting kit. Keep a broad sun and wave on the shield for readability at N64 size.

| Whole-match option | What makes it fun | Tradeoff |
| --- | --- | --- |
| **Spear and shield** · first choice | Carry the shield ahead of the ribs, spear cocked above it. Sprint into a rim check and stab over the top. Down B snaps a projectile back. | The disk can hide his stride. Angle it outward and keep the knee and jaw clear on both sides. |
| **Spear only** · alternative | Both hands slide along the shaft. Switch from a long running thrust to a close butt strike, vault up with the spear, bat a projectile back with a fast sweep. | Cleaner silhouette and more room for handwork. Loses the famous shield and the natural explanation for reflection. |

[Cú](cu-rising-spear-r37.md) can stand his ground and keep stabbing. Achilles uses his feet to get a second hit. His signature play is to dash past the opponent’s first landing spot, reverse and catch the retreat. On select he lunges toward the camera. His idle rocks on the balls of his feet. His taunt is a sharp challenge. He wins with a raised spear and a roar.

## Rage

**Add 1% to outgoing damage for every 4 percentage points on Achilles.** Start with a +30% cap at 120% as a tuning proposal. Calculate the fraction at every point of damage. The examples below are samples of one straight line.

| Achilles’ damage | 0% | 20% | 40% | 60% | 80% | 100% | 120%+ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Bonus | 0% | 5% | 10% | 15% | 20% | 25% | 30% |
| Fresh 20% hit | 20 | 21 | 22 | 23 | 24 | 25 | 26 |

Use `1 + min(currentPercent, 120) / 400` once on direct hits and throws. Keep the [existing round-up](../extra_characters/Achilles/AchillesStrength.asm) before stale moves reduce damage. Jack is happy with the early extra point on small hits. Healing reduces rage and the next stock starts at base power.

Drive the crest and bronze tint from that same fraction. Let a red pulse across the armour quicken, his breathing get harder and his battle cries grow rougher. Keep costume colours distinct and native hit flashes visible. Neither the shield position nor the moves change with rage. Save a silver flash and a ringing sound for charged B.

## Make every action quick

- **Movement.** Aim for the fastest opening dash and a top-tier sprint. Quick walk, hard cuts in either direction, immediate brake, short jump squat, fast air steering, sharp fall and springy landing. Race Sonic and Falcon from a standstill, then turn back after one body length. Check the first step after landing too.
- **A attacks.** Start with a three-frame close check into a short thrust. Give the angled forward tilts a precise tip, up tilt a fast scoop and down tilt an ankle cut. Carry momentum through dash attack. Smashes snap forward, overhead or low on both sides. For the big lunge, let a miss carry him past the target so the other player can turn and punish.
- **Aerials and throws.** Quick neutral sweep, diving forward point, rear butt strike, rising point and a straight downward stab. Give each a quick landing that flows into a dash. Grab on the move and throw with a hard forward shove or a fast pivot.
- **Neutral B.** Tap for an immediate overhand stab. Hold to draw the hand behind the helmet, tip angled down. Try half a second to full charge, then a single explosive stride. In the air, angle down through descent. Check that the charge pose reads differently from the running carry.
- **Down B and Up B.** Snap the shield forward to reflect. Launch up and forward behind its rim for recovery. Test a ledge R43 just misses, then check attack power separately. Try the sweep and vault in the table if we choose spear only.

## Build order

1. Start fresh from the [R43 workspace](../artifacts/boris-r43-dec22/workspace/). Preserve the original package as a control. Author a new body, textures, equipment and poses. Check front, profile, both hands and packed cost. Compare against R43 Achilles and Cú at match scale in both directions. Start with the shield sprint shown above.
2. Make the first playable build about speed and rage. Bind selection, idle, sprint, pivot, jumps, landings, shield and hurt reactions, close A and the running attack. Export the scene, model, motions and move data together. Race, turn, chase and hit. Check that two Achilles can have different colours and power. Lose a stock and repeat.
3. Finish specials, grounded moves, aerials, grabs and throws. Check touching through tip range against Kirby, Mario and DK. Watch hit, miss, interruption, landing and return of control at normal speed. Tune recovery and shield safety against a second player trying to escape.
4. Finish costumes, portrait, calls, entrance, taunt and results. Review the remaining actions and transitions through respawn and rematch. Check memory, drawing cleanup and Tag Team. Hand off a qualified ROM with its actual ID, hash, comparisons and outstanding checks. Record Jack’s Project64 and N64 results separately.

Concept and source review only. R43 still contains the original fighter.
