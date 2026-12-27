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
  Rank the rest by what two players will notice in a stock. A convincing
  shared motion can stay. Spend the time on the missed punch or unclear special.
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
   move before extending it to siblings. Choose the comparison from the
   [recurring playtest checks](#recurring-playtest-checks) before authoring.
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
   candidate. If Jack asks twice, find the case the last check missed. Make
   a change big enough to see at normal speed or to change the outcome in
   that case. Keep a nearby success as a control. Once convincing, save a
   stable checkpoint. On a full pass, name the next gap and start it
   immediately. On a focused request, hand off.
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

## Recurring playtest checks

Run the relevant checks during development. Compare at two-player camera
distance. For a first build, use a familiar move with a similar job as a
reference for scale, timing and reach.

### Can P2 tell what each special does on the first try?

Watch neutral B, Up B and Down B **without captions** at normal speed.
Start with a miss, then a hit where applicable. After one viewing, describe what you
actually saw. Where did it come from, what was dangerous, and what changed?
A missed grab should still look like a grab. A slam should move the whole
body through impact. If it takes a replay to tell water from ice, fix it.

Give each move a signature moment. Let the body wind up, make the release
unmistakable and carry the force through recoil or landing. For more
**pizazz**, choose the cue the move needs, such as jets igniting as the boots
lift or a [fast, continuous jet breaking into spray](../../../../docs/gyarados-stadium.md).
Check size, speed, origin, depth, sound and cutoff against the actual travel
and hit window. Keep both players visible. If the effect hides a weak pose,
watch the body alone. If the move feels like nothing happened, check what
it actually did to P1 or P2 before adding effects.

### Can this fighter get back to the stage?

Judge Up B's spectacle and **recovery reach** separately. Compare a low
vertical return and a wide diagonal return on both sides. Start from the
same landmark already falling with the last jump spent, then try with a
jump saved. Compare neutral and steered travel. Include any extra jumps,
glide or flight in the verdict for the whole kit.

Measure the drop before launch, net rise from the button press and sideways
distance. Compare against a fighter with similar air options. Follow
the route through ledge catch or safe landing where observable.
Did the fighter stall in startup, fall short, pass underneath or sail past
without grabbing? Tune that cause. Preserve intentional tradeoffs and a
punishable miss. [R53's travel checks](../../../../docs/recovery-r53.md#recovery-measurements)
show why a strong rise from rest can disappoint late. If the test omits the
ledge, report travel only and leave pickup open for Jack.

### Does down smash look like one deliberate attack?

Compare **down smash** (flick down + A on the ground) with down tilt.
Try a quick release and a charge where supported. Follow the load, support
foot, hips, striking arc and return to stance. Put a short opponent close
in front and behind, then reverse facing. Is there a convincing transfer
of weight into the rear strike? Can you see what hits on each intended
side at the active frames?

If it looks like two unrelated kicks, a split, a floating spin or a limb
reaching backward while the body stays parked, change the action. Choose
something this fighter would do. [Mises sweeps a book low](../../../../docs/mises-seminar.md),
[Optimus plants both boots and slams both fists](../../../../docs/optimus.md),
and [Zangief shifts his weight for the second kick](../../../../docs/zangief-cyclone.md).
Preserve the intended coverage and timing unless the design calls for a change.
Keep deliberate comedy when it fits the brief.

### Does the hit land and does it matter?

- **Reach.** Start touching a short fighter, then try a regular and a tall
  one. Step out to the visible tip and just beyond. Try a falling aerial
  early and late, a running attack from dash and full run, and a rising hit
  beside P2 as well as underneath. Follow jab two after jab one's pushback.
  Look for gaps inside the arc and poses that outlast the active frames.
  Keep punches natural against short targets. Check timing, body travel
  and inner coverage. [R52](../../../../docs/contact-r52.md#reading-the-roster-review)
  shows why a geometric estimate alone can mislead. Reproduce suspect
  misses with both fighters before deciding which hitboxes need work.
- **Payoff.** Pick the move people should remember, even if it's running A.
  For a finisher and both throws, compare P2's direction and distance over
  the same ticks from release or impact at low and higher damage, with the
  same target and starting positions. For a setup, can P1 land the
  [intended follow-up](../../../../docs/mk-combo.md) while P2 tries to escape?
  Check the shield or miss for counterplay. Keep damage and launch stable
  on a reach fix. Change power when the intended payoff calls for it.

## Choose the next group

After the baseline, follow dependencies and feedback. [Mundo's plan](../../../../docs/drmundo-plan.md)
shows how to carry one personality through successive builds. Split a group
when one move needs its own pass. Each candidate should include the preceding
checkpoint's approved work. Recheck affected groups when the rig, bindings,
mechanics or shared clips change.

| Group | What would persuade a second player? |
| --- | --- |
| Specials and props | Preserve requested signatures and invent missing moves from the brief. Define each move's job, tell, payoff and counterplay. Try ground and air, tap, hold, release, interruption and recovery. Track props in both facings from grip through flight, impact, reuse and cleanup. Look for a tiny projectile, a duplicate in the hand, stiff flight or a stray edge. Retest contact after resizing. |
| Unique trait, when present | Give flight, a transformation or a resource its own pass before dependent actions. Define entry, limits, feedback and exit. Try attack, hit, grab, landing, ledge, KO, respawn and two copies at once. Can one player exhaust or cancel it without changing P2? |
| Everyday movement | Connect idle, walk speeds, dash, run, brake, turn, repeated reversal, crouch and the next step. Watch long drops from a platform, first jump, double jump and Up B separately through landing. Include fast fall. Can you see the body settle after the apex and keep moving? Look for a frozen last frame, a borrowed flip or a snap to idle. Use the fighter's own anatomy and equipment. |
| Ground A | Check jab chain and exits, tilts, dash attack, smashes, charge and angles. Compare tapping, holding and uneven taps on a [rapid attack](../../../../docs/cu-rising-spear-r37.md) through a second loop and release. Does run into A carry through? Compare each smash with its tilt and give the rear half of down smash its own look. |
| Aerials and landings | Give neutral, forward, back, up and down A distinct silhouettes. Check rising and falling contact. Finish high into fall, then land during startup, hit and recovery. Check normal, auto and Z-cancel routes into the next input. [Sub-Zero's run and landing review](../../../../docs/mk-flow.md) caught differences between shared kits. |
| Grabs and throws | Watch both actors together through miss, catch, pull, hold, timeout or escape and both throws. Does P2 sit in the grip and leave in the promised direction? Try different sizes, both facings, swapped roles and an immediate re-grab. Trace the [hold exit](../../../../docs/throw-audit.md) through exactly one release and safe return to control. |
| Reactions | Check shield, roll, hurt, tumble, tech, get-up, ledge, item use, KO and rebirth. Look for inherited poses, backwards equipment or effects persisting into the next stock. |
| Acting and sound | Give selection, entrance, taunt, alternate wins and defeat a shared idea with distinct moods. Interrupt the taunt and lose a round. Check fighter voice, effort, impact and KO cues in context. Record audio sources and deferred requests. |
| Character select and identity | Compare waiting and confirmed poses, portrait, flash, name and nameplate, costumes, HUD, stock icon and announcer pronunciation and level with a neighbor at actual size and volume. Check scale and facing in select and battle separately. Change color, back out, reselect with P2, lose a stock and start another round. |

## Finish the whole fighter

Run the [motion review](motion-quality.md) across the reachable kit and use
the [two-player checklist](../../../../docs/fighter-polish-checklist.md) to
look for gaps between groups. Watch a sequence from selection to rematch.
Repeat the riskiest transition with two fighters, especially a throw into
another grab, a mid-run reversal or a special interrupted by landing.

In the existing review notes, give each B move, recovery reach and down
smash a verdict with the moment or result that supports it. State what the
evidence leaves open. Reuse current checks while the build still matches.
For example, “Up B jets light as the boots lift. Late diagonal gains height
but barely travels farther forward. Ledge catch untested.”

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
