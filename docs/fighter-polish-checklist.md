# Fighter polish checklist

[Fillable one-page playtest card](../output/pdf/fighter-playtest-card.pdf) · [Playtest builds](../Playtest/README.md) · [Full motion review](../.codex/skills/develop-smash-remix-character/references/motion-quality.md)

**Can you recognize this fighter before anyone presses B?** Watch them change direction, miss an attack, fall, get up and lose a round. These are the moments a player sees between the highlights.

Bomberman felt more like himself when his gloves cleared his helmet, his feet paddled on the way down and his whole body followed a punch. The next big improvement came when the player could actually **land** the punch. Give each fighter their own movement, then test whether the controls deliver what that movement promises.

## Start with two players

Copy the checklist into the fighter's notes or save a fresh copy of the card. Record the **fighter, exact ROM, platform, opponent and stage**. Pick two traits from the source material and an action that should show each one. A heavy fighter might need a planted stop and a deliberate rise. Bomberman's buoyant step and eager salute suit him.

Play a stock normally before looking for faults. Ask the other player **“Which move did you expect to land?”** Then try the checks below at normal speed with sound on. Start with a short opponent, swap to a large one and try both directions. Leave untested items open.

**Short on time?** Reverse a run twice, land a falling attack, recover from high up, hold an opponent and lose a round. Those five situations exposed a crash, a long freeze, a missing fall, a floating opponent and a misplaced victory pose.

### Selection and movement

- [ ] **01 · Select and enter.** Open character select with player two already visible. Change color, select, back out and reselect. Check portrait, name, icon, call, pose, entrance and first idle. Can both players tell the costumes apart?
- [ ] **02 · Stop and reverse.** Idle for two loops. Walk slowly and quickly, dash, run, release. Run right, snap left, then right again mid-stride. Watch feet, lean, braking and the first step out. Repeat with A as the run starts and at full speed.
- [ ] **03 · Duck and rise.** Tap down, then hold through a breath. Watch the top of the silhouette and the planted feet. Try a low attack and release. Can you tell a held crouch from idle across the room?
- [ ] **04 · Jump and fall.** Walk off a platform, jump forward and back, double jump early and late, then fast-fall. Watch the load, apex, descent and soft or heavy landing. Check for hidden limbs, repeated poses and a snap back to idle.

### Attacks and contact

- [ ] **05 · Basic A attacks.** Tap through each jab, stop the chain early, then try forward, up and down tilts and running A. Does the body drive each hit? Can the low move touch a short fighter beside you? Does the running move carry momentum?
- [ ] **06 · Smashes.** Try forward smash and its angles, up smash under and just in front of a target, and down smash on each intended side. Do the windup, step, impact and follow-through make each one feel stronger than its tilt?
- [ ] **07 · All five aerials.** Use neutral, forward, back, up and down A. Call the direction from the pose alone. Jump past the opponent for back air, rise directly underneath for up air and descend onto them for down air. Try early and late contact.
- [ ] **08 · Landing and control.** For each aerial, land during startup, contact and recovery where possible. Also let it finish high in the air. Try moving or shielding immediately. Does the pose end when control returns? Is a held strike still dangerous during the intended part of the descent?
- [ ] **09 · Grab and throw.** Miss once, catch, wait, then throw forward and back. Watch both bodies from first touch through separation. Check hands, facing, floor height, windup, release and follow-through. Swap sizes and let the other player grab you.

### Specials and the rest of the match

- [ ] **10 · Specials and props.** Try neutral, up and down B from the ground and air. Test tap, hold, release, interruption and walking off an edge where supported. Follow any prop from hand to world, first floor contact, rest, reuse, hit, shield and disappearance. Check size, angle, sound and timing at match scale.
- [ ] **11 · Recovery and reactions.** Use Up B high above the stage and from below the ledge. Watch the moment thrust ends, the fall and the landing. Shield, roll, take a hit, tumble, tech, get up, grab the ledge and return. Lose a stock. Check that expressions, equipment and effects reset on respawn.
- [ ] **12 · Finish both ways.** Taunt and interrupt it. Win, lose, see alternate poses and start another round. Check the face, nameplate, framing, applause and return to neutral. Listen to the call over music and compare volume, timing and character with a neighboring fighter. Check effort, impact, hurt and KO sounds during play too.

## When a move feels wrong

**Start with the player's exact input.** Compare the last delivered ROM and the candidate at the same camera scale, speed and spacing. Watch once without overlays. Then slow down the moment where the picture and the player's expectation diverge.

For a stiff move, pause at **preparation, contact and recovery**. Can you tell what comes next, where the force comes from and how the fighter catches their weight? Bomberman glances back before his heel kick, folds one leg under the other in neutral air and lands boots first with his gloves trailing. A glance or a delayed hand can do more than another spin.

| What the player says | First thing to check | What we learned from Bomberman |
| --- | --- | --- |
| “It looks stock.” | Can you see the signature body parts in profile? Try hiding the effects. | His [custom fall](bomberman-movement-20261214.md) hid his gloves and overlapped his boots. Separating their arcs made the descent read. The [held crouch](bomberman-aerials-and-crouch-20261216.md) went from a one-pixel drop to eleven at the same scale. |
| “Nothing happens when I run and press A.” | Follow displacement through the hit. Try the input from dash and full run. | The [dash attack](bomberman-run-jet-and-bombs-20261216.md) actually started. It stopped him dead. A sliding boot gave the input a visible payoff. |
| “I can barely hit anyone.” | Start touching, step out to the visible tip, then just beyond. Check above, below and behind where intended. Compare the striking limb with the hitbox on the first, middle and last active frames. | [Down tilt](bomberman-reach-and-throws-20261216.md) missed even point-blank. Lower jabs, a deeper sweep, a stepping forward smash, a rising headbutt and a two-sided spin solved different spacing problems. |
| “It looks right but misses on the way down.” | Compare the *visible* hold with the *active* window. Test an early press and a late one against a moving target. | The [five new aerials](bomberman-aerials-and-crouch-20261216.md) gave him two punches and three kicks. Later passes extended [neutral and down air](bomberman-reach-and-throws-20261216.md) through descent. [Up air](bomberman-results-and-up-air-20261216.md) went from 5 to 12 active frames with a wider arc. Damage stayed the same. |
| “He freezes.” | Trace the route into the pose, the clip it selects, its playback speed and the first actionable frame. Try every other route into that pose. | Ordinary fall worked while [post-jet fall](bomberman-run-jet-and-bombs-20261216.md) stood still. Two [aerial landings](bomberman-stage-clear-20261215.md) ran at 1% speed. The fix returned both to a 12-tick landing. |
| “It's floating.” | Inspect the drawn object against the floor or both fighters together. Check the first frame, settled hold and release. | The game [ignored the bomb's scale](bomberman-stage-clear-20261215.md) when drawing it. A [throw](bomberman-reach-and-throws-20261216.md) could deal damage even though the opponent floated behind Bomberman during the hold. |
| “It doesn't feel like the source game.” | Compare a reference at gameplay size. Pick the detail that survives at that size. Listen to the exported audio in context. | The whole [bomb tilted](bomberman-run-jet-and-bombs-20261216.md) together. A short fuse and highlight helped sell it. Larger jets made thrust visible. The [dance](bomberman-stage-clear-20261215.md) linked selection and taunt. A [new name call, victory hop and losing applause](bomberman-results-and-up-air-20261216.md) gave each result its own mood. |

## Hand off the next fix

- [ ] **Reproduce first.** Prioritize crashes, loss of control and repeated reports. Record the exact sequence, including the preceding action. A successful run-stop test missed Bomberman's [run-reversal crash](bomberman-stage-clear-20261215.md).
- [ ] **Change the smallest thing that explains the miss.** Check pose, body travel, contact location and active time separately. Keep damage and launch stable during a reach pass. Choose timing for this fighter's style. Bomberman's numbers are examples.
- [ ] **Recheck the neighbors.** Test both facings, the miss, the hit, interruptions and the next action. After a prop resize, retest placement, pickup or kick, collision and cleanup. Recheck shared clips in every role. A losing slot once played the win.
- [ ] **Save the evidence.** Give one specific next test. Record source or preview findings, compiled behavior and live results separately. Keep unreviewed actions visible in the [motion review](../.codex/skills/develop-smash-remix-character/references/motion-quality.md).

| Build and setup | Card # and input | Expected → observed | Next check |
| --- | --- | --- | --- |
| Example · R15, offline, mirror match | 05 · stand touching, down tilt | Boot sweeps the feet → misses on all active frames | R16 reached on all six offline. Try a moving short fighter in a match. |

**Prompt for the next fighter**

> Run `docs/fighter-polish-checklist.md` on **[fighter]** against **[last playable build]**. Keep **[two character traits]** visible in ordinary movement. Start with **[player report or weakest moment]**. Identify any missing or generic actions yourself, compare the move in context, and follow it until control returns. Preserve the moveset's intent. Report what changed, what remains unreviewed and the three most useful things to try with a second player.
