# Zangief · The Red Cyclone

**December 24 · Moveset proposal for a fresh start.** [SNES poses](https://www.spriters-resource.com/snes/supersf2/asset/5560/) · [Current roster](../Playtest/README.md) · [First playable test](#first-playable-test)

**A patient wrestler and a shameless showman.** He stalks with open hands, explodes into the first grip and takes a moment to enjoy the crowd after a win. Walk through a fireball with the lariat. If they shield, get close and piledrive them. If they jump, meet them upstairs. If they retreat, put both red boots where they're going.

## What to take from the SNES

I inspected two sprite sheets at full size. The [World Warrior / Turbo sheet by malevka1](https://www.spriters-resource.com/snes/streetfighteriistreetfighteriiturbo/asset/506984/) is the guide for the hunched walk, broad shoulders and quick changes of pose. [Lord Zymeth's Super Street Fighter II sheet](https://www.spriters-resource.com/snes/supersf2/asset/5560/) labels the move families. These are the most useful places to look.

| On the Super sheet | What to look for | Use in Smash |
| --- | --- | --- |
| Fourth row, jumping kicks | A tucked knee, then both boots together with the body almost parallel to the floor | Forward Air |
| Same row, crouching kicks | One hand on the floor, opposite arm arched high, boot skimming the mat | Down Tilt |
| Next row, Siberian Splash and Knee Drop | A long chest-first dive beside a compact bent-knee attack | Neutral Air and Down Air |
| Lariat and the throw rows below | The arms describe the spin. The suplex arches back. The piledriver turns a compact pair around one axis. | Down B, Back Throw and Neutral B |

Use the [original SNES playthrough](https://www.youtube.com/watch?v=o11FLtnDzbo) and [Super SNES playthrough](https://www.youtube.com/watch?v=JjO0t92jroY) to check rhythm and how both bodies travel. The sheets show individual poses. They don't establish the duration of a hold, contact timing or the opponent's path. Those timing checks remain open. [Nintendo's Turbo manual](https://www.nintendo.com/es-es/games/oms/snes-classic/manuals/sf-2-turbo/manual.pdf#page=9) names the close spinning grab **Spinning Pile Driver** and the arm spin **Double Lariat**.

## Three ways to throw, three different reasons

Use a regular grab for position and **Neutral B** for a point-blank finish. Keep the inputs simple. Zangief does the 360 himself.

| Input | Move | What the two players see |
| --- | --- | --- |
| Forward Throw | Over-the-shoulder toss | Turn his back into P2, sink under their hips, pop them over one shoulder and release **high and forward**. Leaves time to chase the landing. |
| Back Throw | German suplex | Lock the waist, plant both heels and bridge backward. **Keep hold through ground contact**, then bounce P2 out behind him toward the edge. He rolls up to one knee. |
| Neutral B | Spinning Piledriver | Catch a grounded opponent through shield at very close range. Cinch, invert, leap, turn a full circle with P2 visibly attached, pause at the top and plunge into a seated slam. One impact launches nearly straight up. Leave a missed grab wide open. |

Make the regular grab reach farther. The piledriver should beat hesitation, lose to an early jump and hurt more than either throw. Start with the old build's [22% on landing](../extra_characters/Zangief/moves_data.asm) as a tuning reference. No remote pull or damage before landing. For airborne Neutral B, try a clearly signaled grab **on touchdown** if B was pressed just before landing. A high attempt misses. Defer carrying someone offstage until the grounded catch is reliable.

## The other two specials

**Down B · Double Lariat.** Both arms shoot out at shoulder height. Let him shuffle either way for two turns, with his boots doing the work. While spinning, projectiles pass through him and his fists can hit on either side. No reflection. Legs stay vulnerable to low strikes. Grabs, startup and the stop give P2 ways in. Start with one clean hit per opponent for the entire spin. In the air, try one shorter turn with normal descent and no extra lift. Clear protection on every exit, including a hit, ledge, landing or stock loss.

**Up B · Aerial Russian Slam.** My one later-series pick comes from [Street Fighter Alpha 2](https://www.videogamemanual.com/ps1/Street%20Fighter%20Alpha%202%20%28USA%29.pdf#page=29). Adapt it into a steep, slightly steerable leap with both hands reaching up. Let him recover even when he misses. If he intercepts an airborne opponent above him, fold them over his shoulder and pitch them forward and down at the crest. Release before the fall so he can't drag both players below the stage. One leap, no refresh on catch. A miss leaves him spread out and vulnerable until he lands or catches the ledge.

The choice for P2 is deliberate. A jump escapes the grounded grab, but Zangief can predict it. He must commit to one or the other. For a strictly SFII version, the alternative is a rising shoulder charge drawn from the jumping headbutt, with a strike instead of a catch.

## Ground A

| Input | Proposed move | Detail to preserve |
| --- | --- | --- |
| Jab | Short left, straight right | Tap twice. One quick check into a heavier shoulder turn. Leave enough space to threaten a grab, with a chance to jump away. |
| Forward Tilt | Standing medium kick | Chamber at the belly, stamp the boot out horizontally, retract. His best walking poke. |
| Up Tilt | Rising forearm | Come out of the crouch under an approaching chin, elbow tight to his chest. Quick anti-air. |
| Down Tilt | Low right kick | Drop onto the supporting hand and stab the right heel along the floor. Hit a crouching Kirby right beside him. Recover still low. |
| Dash Attack | Running clothesline | Two pounding steps into one crooked arm. Carry his weight through contact and stagger on a miss. |
| Forward Smash | Heavy straight punch | Draw the fist to the ribs, take a big step and drive the shoulder past the lead knee. Aim high, level or low. |
| Up Smash | High roundhouse | Tilt away and swing a red boot above the mohawk. A slow, powerful arc with a clear overhead payoff. |
| Down Smash | Heavy sweep | Plant the hand deeper than Down Tilt and swing the extended leg through the front and rear. Each side hits as the heel passes. |

## Aerials

| Input | Proposed move | How to read it in motion |
| --- | --- | --- |
| Neutral Air | Siberian Splash | Spread out chest first, arms wide, boots trailing. Broad enough to land across either shoulder. Catch his weight on both hands. |
| Forward Air | Horizontal dropkick | Tuck, turn sideways, punch **both boots** straight ahead. Hold the heel contact into descent, then draw the knees under him. An early landing should visibly interrupt the extension. |
| Back Air | Back elbow | Look over the shoulder, twist the ribs and spear the elbow behind him. Short, sharp and easy to distinguish from the dropkick. |
| Up Air | Jumping headbutt | Pull the knees in, tip the chin back and drive the forehead up. Faster than the Up B catch. |
| Down Air | Knee drop | One knee down, one leg tucked behind. A brief spike at the knee, then a softer descending hit. Land kneeling and shove back up. |

## Build in small passes

These are proposed milestones. No Zangief build has been made for this plan.

1. **Z01 · Stance and first catch.** Preserve the existing package separately. Start a fresh fit from the supplied CadNav OBJ and textures. The OBJ, material and eight BMP files match the [source lock](../scripts/zangief/source-lock.json). The original game and ripper remain unverified. Compare source, new fit and packed front and side views. Keep the squat open-handed guard, thick neck, mohawk, scars, broad chest, red trunks and boots legible at match size. Get selection, movement, safe basic attacks and the first grounded piledriver into a scoped build.
2. **Z02 · Wrestling.** Finish both regular throws and the piledriver as paired performances. Review catch, miss, held opponent, interruption, release and immediate re-grab. Test both ledges, slopes, small and large targets, and a mirror match.
3. **Z03 · Specials.** Move the [old Up B lariat](../extra_characters/Zangief/main.asm) to Down B and give it grounded travel. Check fireballs from both sides, low kicks, a grab during the spin and the first projectile after it stops. Test the new recovery from below both ledges with and without P2 overhead.
4. **Z04 · Movement.** Stalk with open hands, take short accelerating steps, dig in on reversal and compress deeply on landing. Check slow and fast walks, dash, repeated turns, crouch, both jumps, ordinary descent, fast fall and the exhausted fall after Up B.
5. **Z05 · Ground attacks.** Start with the low right kick. Check all angles, charge, jab exits, running contact and low profiles. Separate the quick kick from the full sweep.
6. **Z06 · Aerials and five landings.** Start with the dropkick beside the splash. Compare rising, descending, early and late contact, autocancels, Z-cancels and first input after landing.
7. **Z07 · The rest of the match.** Check shielding, rolling, damage, tumbles, get-ups, ledges, items, KO and rebirth. Give the crowd a grin and a double biceps pose on selection, a chest slap and beckon for the taunt, an arms-high victory and grudging applause on defeat. Finish the entrance, alternate wins, colors, portrait, name, stock icon, announcer call, voice and impact sounds.
8. **Z08 · Full review.** Watch the [whole kit](../.codex/skills/develop-smash-remix-character/references/motion-quality.md) from select to rematch. Track each weak or unreviewed action and repeat the weakest pass. Carry each approved change into the next playable build. Compare at the same speed, camera and spacing against the previous delivery. Keep compiled checks, visual judgments and Jack's Project64 and N64 results separate.

## First playable test

**Start with the [reported crash](../CHARACTER_PRIORITIES.md#zangief).** The December 9 trigger remains uncertain. [An older capture trace](zangief-first-capture-crash-20261211.md) lost the opponent attachment as the hold began. [R6](near-completion-rom-r6-20261211.md) passed one repaired sequence offline. Recheck that boundary before expanding the throws.

On Dream Land, walk up to Mario, let go of the stick, then tap B. Watch both fighters from the first grip through the spin and impact. Have both players jump as soon as they can, then grab again and swap sides. Repeat against shield, an early jump and just outside reach. **One clear slam, one release, both controllers working.** If the attachment breaks or control sticks, fix that before adding another grab.
