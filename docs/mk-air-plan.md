# Shared Mortal Kombat attacks · Roadmap

[N50 test ROM](../artifacts/n50/MK-AERIALS-20261219-SRAM32.z64) · [Interactive comparison](../artifacts/n50/view/index.html) · [Full speed GIF](../artifacts/n50/view/attacks.gif)

Pick **Scorpion 0x4D** and **Sub-Zero 0x4E**. Use **32 KB SRAM** with a save separate from the R42 full roster.

The starting point is the [N49 high punch and uppercut build](mk-punches.md). Both fighters keep their own rigs and guards. Use the same attack shapes and distinguish the force and recovery.

## Phase 1 · Jump attacks and the somersault

- Reopen the somersault. Jack liked the idea, but the flip in the earlier build felt out of place during a match. Check backward jumps, double jumps, attacks before the apex and early landings. Favor a compact upright tuck that can open directly into an attack. Keep a full flip as an option for a deliberately acrobatic move later.
- Make Forward Air the signature jumping kick. Show the tucked start, a long diagonal striking leg, the other knee folded under the fighter and the rear fist up by the head.
- Give Neutral Air a compact jumping punch. Give Up Air the rising vertical kick.
- Check the return to falling and the three landings. Compare both fighters and both facings with N49 at the same camera scale. Test the transitions out of short hops and late dives in a match.

### N50 playtest

Try a backward double jump and attack while the knees are tucked. Repeat on the way down. Short hop into Neutral Air against a standing opponent, then aim Forward Air at their legs. Try Up Air from beneath a platform. Swap sides and compare which moves connect, how the landing feels and whether the tuck reads smoothly during a match.

### N50 review

The [classic jump poses](https://www.mortalkombatwarehouse.com/umk3/scorpion/sprites/) guided the direction of the strikes. The animation keys are new on each supplied rig. See the N49 and N50 frames for [Scorpion](../artifacts/n50/view/Scorpion-compare.png), [Sub-Zero](../artifacts/n50/view/SubZero-compare.png), [both double jumps](../artifacts/n50/view/back-jump.png) and [the silhouettes](../artifacts/n50/view/silhouettes.png).

| Changed action on both fighters | Offline verdict | Check in a match |
| --- | --- | --- |
| Forward Air | The raised fist clears the head and the tucked leg makes the diagonal boot easy to pick out. At first contact the leg reaches about 30° below horizontal. | Does the heel reach low enough on approach? |
| Neutral Air | A compact downward punch clears the raised knee. The glove carries a single forward hit. Scorpion loses the old rear boot coverage. | Check close-range trades and crossing over an opponent. |
| Up Air | The leg opens upward past the mask and the other leg trails. The far arm can disappear behind the kicking leg from the side. | Check the angle and reach overhead. |
| Three landings | Each absorbs the drop through bent knees and returns to the fighter’s own guard. | Check early contact, late contact and landing during the active strike. |
| Backward double jump | The full turn and its pivot are gone. The body stays upright through the tuck, then opens into the existing descent. Keep the somersault idea available for a later move. | Check immediate attacks and specials, especially before the apex. |

The 14 clips retain N49’s durations, attack windows, autocancels, damage and launch settings. Ground attacks, jump physics, the initial backward jump, forward double jump, fall loops and all other actions are unchanged. Other attacks, specials, reactions and presentation were outside this visual review.

Both saved scenes reproduced the changed clips. The [compiled checks](../artifacts/n50/Pair/commands.json) covered both facings, three fighter sizes, 216 active aerial contact samples and 60 landing cases. Both double jumps played for 35 ticks and released the hidden joint on entry to aerial fall. The [interruption checks](../artifacts/n50/Pair/interrupts.json) loaded each attack at tick 10 on both sides and verified all 25 body joints. They select the action directly. Button routing, opponent responses, stage collisions and live match feel still need a Project64 or hardware playtest. The viewer uses [packed poses](../artifacts/n50/view/review.json) with example transitions in place.

Continue from `codex/mk-aerials` or `artifacts/n50/workspace`. The paired build SHA-256 is `3b947bc42e14cccf1147bbd675b29f7f74308263bff931c595a1b7ff85617f4d`.

## Phase 2 · Standing and running attacks

[N51](mk-tilts.md) adds three angles of Forward Tilt, a close rising elbow for Up Tilt, a crouching front kick for Down Tilt and a driving knee for Dash Attack. Match review is pending.

## Phase 3 · Remaining aerials and connections

[N52](mk-rear-air.md) adds a turning rear heel for Back Air, a descending hammer fist for Down Air and a landing for each on both rigs. All five aerials went through the compiled landing and double-jump interruption checks. Match review is pending.

[N53](mk-flow.md) carries the pose at touchdown into all five landings on both fighters, adds moving falls after both jumps and Up B, and brings Sub-Zero’s sprint and knee into line with Scorpion’s. Try the same attack at different heights.
