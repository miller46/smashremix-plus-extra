# Base Human

**Goal** — Add a new human by fitting their look, giving them a name and choosing any exceptions. A fighter with no exceptions should already be playable from character select through a rematch.

The first proof is a tall, lean fighter with big hair facing a shorter, broad fighter in a bulky jacket. Both should plant their feet, land the same punches and kicks, and throw each other cleanly. Then give just one of them a new taunt. That should be the only action that changes.

## A brief for each person

- A name, a picture or model, and the two or three features that should read across the room. Front and profile references help with unusual hair, clothing and proportions.
- A rough height and build relative to the base. “A head taller, narrow shoulders, long coat” is enough to start.
- Optional changes such as a wave for the taunt, a different Neutral B, or extra knockback resistance. Omitted choices use the base.

Use the [new fighter workflow](../.codex/skills/develop-smash-remix-character/references/new-character.md) with a **Base Human** starting option. Keep supplied meshes, textures and credits with their fighter. If a selected source is missing, keep that likeness open while developing the shared body.

## What gets reused

| Shared once | Fitted to each person | Optional exceptions |
| --- | --- | --- |
| Joint names, hierarchy, hand and item attachments | Body dimensions, face, hair, clothes, shoes, accessories and colors | An unusual proportion that needs a separate fit |
| Stance, movement, attacks, falls, reactions, grabs, throws, specials and presentation poses | Foot placement, hand contact, body coverage and menu framing | A particular action, taunt, entrance, victory or defeat pose |
| Timing, damage, speed, jump, gravity and gameplay weight | Name, portrait, stock icon, nameplate and identity sounds | A special with its own behavior or an intentional balance change |

**Keep appearance and gameplay separate.** A bigger belly needn't make someone harder to launch. Measure height to the skull and fit hair afterward. Fit hurtboxes to the body, excluding hair, hats and loose clothing. Compare the reach of a jab, kick and grab against the base at the same spacing. Flag size-driven differences before accepting them as balance changes.

## Build order

### 1. Recover the starting rig

Recover the [original Humanoid checkpoint](humanoid-checkpoint.md) from Git tag `humanoid-foundation-checkpoint-2026-09-19` in isolation. It has a 26-joint mannequin, a breathing idle and a joint test. Most actions were inherited, and live qualification remained open. The [original workflow](humanoid-foundation.md) used fixed joint positions and the mannequin supported only vertex colors. Verify textured faces and clothes in the first export.

Preserve the native joint roles and hidden attachments. Keep the template outside the selectable roster, for example in `extra_characters/_BaseHuman/`, with its own tools in `scripts/base_human/`. The [appender](../character_appender.py) skips underscored folders. Leave the [existing fighter pipelines](character-consolidation.md) intact.

### 2. Fit three bodies before authoring the whole moveset

Make an editable, unarmed reference human in simple clothes, plus the two extremes above. Start with the same joint layout. Shape the chest, waist, hips and limbs around the joints. Test modest height changes with uniform scale. For genuinely different limb lengths, derive a fitted rest pose and adapt the shared motions to those lengths during export. Keep animated bone stretching out of the game.

Record foot plants, fist and boot contact, grip and release on the shared timeline. Use each body’s measurements to place feet on the floor and hands on their targets at those moments. Check shields, ledge grabs and item placement too. If a pose fails on a broad chest, try a wider elbow path for that build and reuse it across actions before making a separate clip.

Use interchangeable heads, hairstyles, tops, bottoms and shoes. Fit sleeves and trouser legs in sections that bend with the limbs. Anchor glasses to the head, a backpack to the torso and a watch to the wrist. Start with rigid accessories. Check elbows against the belly, chin against the collar, knees against the coat and hair against the menu frame. Compare source and fitted front and side views, then all three at one match camera scale.

### 3. Make the first two-player test

Stage the two extremes as separate selectable fighters in an isolated test build. Give them a shared guard, walk, dash, reversal, crouch, jump, fall, landing, jab, forward kick, grab, hold and both throws. Record any inherited actions. Use the [walk repair](ninjas-r39.md) and [throw regression checks](throws-r44.md) to catch backward knees, sliding boots, floating opponents and loss of control after release.

On flat ground, walk past each other, reverse twice, jump and fast-fall. Trade punches and kicks up close and at maximum range. Miss a grab, hold, throw each way, then immediately grab again. Swap roles, lose a stock and rematch. Check that hands meet the opponent, feet meet the floor and both players can move again. Fix shared defects once and repeat on all three bodies.

### 4. Complete the common fighter

Build out the rest in playable groups. Keep a straightforward unarmed fighting style with clear anticipation, impact and recovery.

1. Finish movement, jumps, descents, landings, shield, dodges, damage reactions, knockdowns, get-ups, ledges, items and respawn.
2. Finish the jab chain, tilts, dash attack, smashes, five aerials and their landings. Check short opponents and both facings.
3. Provide usable ground and air versions of Neutral B, Up B and Down B. A driving punch, rising recovery and low sweep are starting ideas. Keep the exact moves open.
4. Give everyone default selection, entrance, taunt, victory and losing poses. Make the name, portrait and icon easy to distinguish at game size.

Watch exported motion at normal speed, including transitions and both actors in throws. Track reviewed actions, weak poses and gaps by version using the [motion checklist](../.codex/skills/develop-smash-remix-character/references/motion-quality.md).

### 5. Make the next human easy to add

Add one creation command and a short fighter description that records the template version, body fit, parts, presentation and exceptions. Resolve the shared defaults first, then apply named changes. A taunt can replace one animation. A new special brings its ground and air animations, timing, hit or release events, effects, landing and interruption behavior together.

Keep one editable motion library. Each fighter gets a self-contained scene, profile, bindings and matched export in `extra_characters/<Name>/`. Refresh inherited actions explicitly when adopting a new template version. Show what changed, preserve local edits and flag conflicts. Export model, animations, move data, dependencies and offsets together. Share authoring work first and measure ROM cost per fighter.

**Acceptance test** — Create a third selectable person from a brief without editing any common attack. Change only their taunt, then replace one special. Confirm the other fighters are unchanged. Improve the base fall once, refresh all three, and verify that everyone gets the fix while the custom taunt and special survive.

Before adding a batch, check roster capacity, save layout, ROM space and simultaneous preview and match memory. Use costumes for color or outfit variants of the same person where supported. Give distinct people their own selections by default. Hand Jack the exact test ROM, current fighter IDs and a short [two-controller check](fighter-polish-checklist.md). Keep offline findings separate from his Project64 and N64 results.
