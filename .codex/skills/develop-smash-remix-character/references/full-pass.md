# One fighter from concept to rematch

> $develop-smash-remix-character Full pass on [fighter].

Add a brief, source path or priority if you have one. For a smaller job, try
`$develop-smash-remix-character [fighter] — aerials and landings only.`
To continue later, use `$develop-smash-remix-character Resume [fighter]'s full pass.`

Give each group the attention it would get if Jack had asked for it alone.
After each playable checkpoint, critique it, write the next small assignment
and carry it out. A plan, a set of authored clips or the first ROM is an
intermediate result on a full pass. Respect explicit review stops.

## Find the starting point

Read the [current handoff](../../../../docs/agent-worklog.md), the fighter's
latest notes and Jack's feedback. Check other owners and jobs. Identify the
last ROM Jack tried, the last delivered ROM and the source that will actually
carry this work forward. A scoped build may be ahead of the daily roster.
Confirm the package, bindings and installed moves before trusting a progress list.
On resume, reconcile any interrupted job and recheck the last good result.

Keep one short plan in the fighter's notes. Start with these decisions.

- **Identity.** Describe the silhouette, attitude and fighting style in a
  sentence. Pick two traits and show how each changes an ordinary movement,
  an attack and a quieter moment. What should P2 recognize before anyone presses B?
  For example, a diver's heavy helmet could lag on a turn, pull them forward
  through a headbutt and need straightening after a win.
- **Keep and change.** Separate Jack's commitments, things he liked, ideas still
  open and your reversible defaults. Inspect the current result yourself. Preserve
  a strong model or move. Reopen crashes, lost control and repeated reports first.
- **Coverage.** Map actual inputs and reachable states to the groups below.
  Mark inherited, missing and already convincing work. Track special traits
  where they affect other groups. Choose the riskiest visible assumption to test first.

For a new design, choose proportions, costume, face, colors and a signature
pose that will read across the room. Block out the mesh and its props. Show
the silhouette at match size before investing in detail. Use [the source
checklist](new-character.md) for new fighters and rebuilds.
Compare source, fitted rest and packed poses from the front and side. Look at
select, match idle, a step and a crouch at game scale. If the same odd posture
survives across poses, isolate mesh, bind, joint axes and export before animating
around it. [Scorpion's first playable test](../../../../docs/scorpion-phase-one.md)
was deliberately this small. Get selection, spawn, basic control and combat
into a scoped build early. Label placeholders. Sketch the missing specials
now, with one sentence each on what the player does and how P2 can respond.

## One pass

1. **Write the next request to yourself.** “For [input or situation], make
   [player-visible outcome] feel [specific trait]. Keep [approved behavior].
   Compare [build and setup]. It succeeds when [observable result for P1 and P2].”
   Choose one coherent group. If the idea is uncertain, try its most revealing
   move before extending it to siblings.
2. **Watch the old version if one exists.** Recreate the lead-in and the next
   input. Use the reported build if known and compare the last delivery with the candidate
   in the same screen, facing, spacing, scale and speed. State the biggest
   weakness you see, even if Jack never mentioned it.
3. **Make it play.** Author the acting, movement, contact, effects and sound
   cues together where relevant. Preserve unrelated tuning. Reopen the saved
   source, export the matched set and [build](build.md). Check what the new
   ROM actually selects, including every affected fighter when moves are shared.
4. **Judge two things separately.** Watch the complete packed motion at normal
   speed without overlays. Can you tell what the fighter intends, where the
   force comes from and how they recover? Then check the compiled inputs,
   travel, active frames and both players' return to control against what you
   saw. Try hit, miss, shield, interruption and the intended follow-up as
   applicable. Recheck adjacent moves and previously approved behavior.
5. **Make the call.** If the picture or behavior falls short, narrow to the
   weakest moment, fix the cause and repeat the comparison on the rebuilt
   candidate. A recurring miss calls for a different test or a stronger
   change. Once convincing, save a stable checkpoint. On a full pass, name
   the next gap and start it immediately. On a focused request, hand off.
   If blocked, record the missing evidence or dependency and continue
   independent work in scope. Leave manual play open for Jack.

**Example assignment** — “Make the charged spear feel like a boxer throwing a
cross. Tuck the shield, load the rear boot and turn through the hips. Keep the
quick jab distinct. Start touching P2, step out to the tip and just past it.
Can the shaft hit once up close while the tip still rewards spacing?”
[Cú's weight transfer](../../../../docs/cu-cross-r21.md) and
[close contact](../../../../docs/cu-contact-r22.md) needed separate verdicts.

Keep a single owner for scene, rig, profile, bindings, code and exports.
If delegation is available and useful within the two-worker limit, give a
reviewer one question and the versioned evidence. For example, “Watch both
landings at full speed. Where does the weight disappear? Name the action and
moment, or say what you couldn't see.” Keep that review read-only. The owner
can do the same review solo. The coordinator handles shared edits, heavy jobs,
review and commits under [the checkout rules](../../../../AGENTS.md).

## Choose the next group

After the baseline, follow dependencies and feedback. [Mundo's plan](../../../../docs/drmundo-plan.md)
shows how to carry one personality through successive builds. Split a group
when one move needs its own pass. Each candidate should include the preceding
checkpoint's approved work. Recheck affected groups when the rig, bindings,
mechanics or shared clips change.

| Group | What would persuade a second player? |
| --- | --- |
| Specials | For neutral, up and down B, define the job, tell, payoff and counterplay. Preserve signature requests and invent missing moves from the brief. Test ground and air, tap or hold, interruption and recovery. Follow a prop from grip through release, reuse and cleanup. Can P1 actually land the [intended follow-up](../../../../docs/mk-combo.md) against P2 trying to escape? |
| Unique trait, when present | Give flight, a transformation or a resource its own pass before dependent actions. Define entry, limits, feedback and exit. Try attack, hit, grab, landing, ledge, KO, respawn and two copies at once. Can one player exhaust or cancel it without changing P2? |
| Everyday movement | Connect idle, walk speeds, dash, run, brake, turn, repeated reversal, crouch, jump and double jump. Follow a ledge drop, ordinary fall, fast fall and the separate post-Up-B fall into landing. Can you see the character's attitude through a stop and the very next step? |
| Ground A | Jab chain and exits, tilts, dash attack, smashes, charge and angles. Distinguish tapping from holding, including uneven taps on a [rapid attack](../../../../docs/cu-rising-spear-r37.md). Check low, close and tip contact against short and tall opponents. Does run into A carry through? |
| Aerials and landings | Give neutral, forward, back, up and down A distinct silhouettes. Check rising and falling contact. Finish high into fall, then land during startup, hit and recovery. Check normal, auto and Z-cancel routes into the next input. [Sub-Zero's run and landing review](../../../../docs/mk-flow.md) caught differences between shared kits. |
| Grabs and throws | Inspect both actors through miss, catch, hold, timeout or escape, forward and back release. Try different sizes, both facings, swapped roles and an immediate re-grab. Trace the [hold exit](../../../../docs/throw-audit.md) even when the release pose looks good. |
| Reactions | Check shield, roll, hurt, tumble, tech, get-up, ledge, item use, KO and rebirth. Look for inherited poses, backwards equipment or effects persisting into the next stock. |
| Acting and sound | Give selection, entrance, taunt, alternate wins and defeat a shared idea with distinct moods. Interrupt the taunt and lose a round. Check fighter voice, effort, impact and KO cues in context. Record audio sources and deferred requests. |
| Character select and identity | Check waiting and confirmed poses, portrait, flash, name and nameplate, costumes, HUD, stock icon and announcer pronunciation and level at actual menu size and volume. Change color, back out, reselect with P2, enter a match and start another round. |

## Finish the whole fighter

Run the [motion review](motion-quality.md) across the reachable kit and use
the [two-player checklist](../../../../docs/fighter-polish-checklist.md) to
look for gaps between groups. Watch a sequence from selection to rematch.
Pick out the weakest remaining acting and the most misleading contact.
[Bomberman's reach](../../../../docs/bomberman-r29.md) needed a dedicated pass
even after the poses improved. Correct material problems with the same loop.
Finish when each applicable group is reviewed in the cumulative build or
has a specific blocker and no independent work remains. Report partial
coverage as partial. Keep unobserved sequences and unresolved defects explicit.

At each checkpoint, update the fighter's notes and leave a short work-log
pointer. Link a versioned comparison that plays at normal speed. Include a
scrubbable view for close timing when useful. Keep the record easy to resume.

- **[Fighter / scope / version]** · owner and matched source · ROM, ID, save type and hash · comparison link
- **Reviewed** — actions and transitions, artistic verdict and gaps, compiled checks, Project64 and N64 results separately
- **Next** — choices to preserve, open issues or deferred options, next focused request and two-controller test

Give Jack **one recommended build to try**, a before/after preview and a short
match with inputs and expected results. Identify the actual build scope and
any unsafe interactions. Keep the [daily handoff](../../../../docs/agent-coordination.md#daily-playtest-checkpoint)
separate. A scoped pass never qualifies the full roster on its own.
