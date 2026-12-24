# Adding people to the roster

**Start with one person, prove the whole trip from character select to a rematch, then make the repeatable parts easy.** The creative test is whether a second player can recognize the fighter at match size and remember something fun about them after one round.

## 1. Turn the list into a queue

Jack can send names, loose notes, costume links, pictures or models in any order. Carry his wording into [the briefs](../NEW_CHARACTERS.md). Separate requested details from suggestions. A name alone gets a row. Fill in routine choices with reversible defaults and keep the list moving.

Track each person in one row with their priority, owner, reference or missing source, two identifying features, signature idea, latest build, evidence and next action. Track manual play separately. Check supplied files and existing project assets first. Preserve originals, attribution and the selected version. For an animated public figure or recognizable copyrighted character, use relevant source material Jack has uploaded. If the identity is ambiguous or a required source is missing, record the exact gap, group questions together and continue with the next ready person.

Respect Jack's stated order. Otherwise start with a recognizable, well-referenced person who tests a real fitting problem, such as a distinctive jacket or hair. Choose a contrasting build second to expose assumptions made for the pilot.

## 2. Build one pilot end to end

1. **Check space early.** Identify the current qualified roster and measure available fighter slots, select-screen space, ROM and save capacity, file limits, and simultaneous preview and match memory. Measure the actual increase after adding the pilot. Shared editing can still produce separate animation files in the ROM.
2. **Choose the look.** Write a sentence about the silhouette, attitude and signature moment. Pick the two or three details that must survive a distant camera. Compare the chosen source with fitted front and side views, then check both facings beside another fighter. Spend detail on the face, hair, clothing shape and colors before small accessories.
3. **Make a standalone selection.** Pin [H04](base-human.md) as the starting motion library. Keep Core, Tall and Stout as regression examples. H04's three-person comparison build is separate from the production roster. Give the pilot its own editable scene, profile, bindings, model, move data and presentation. Keep inherited actions explicit. Fit hurtboxes to the body and retain base gameplay weight unless the brief calls for a change.
4. **Build the baseline first.** Assemble a private candidate. Check selection, entry, movement, attacks, both throw directions, recovery, defeat, results and return to play. Save this working version before adding unusual behavior.
5. **Give the fighter a signature.** Choose something that suits this person. A jacket adjustment after a win, a distinctive stance or a quick challenge can carry the idea. Finish the portrait, nameplate, stock icon and player-color readability. Review the signature at game scale and improve the weakest moment.
6. **Integrate early.** Add the pilot to a private copy of the current roster. Rebuild from saved sources, check the actual assigned ID and exercise the combined build. Keep the previous qualified ROM available. Give Jack the exact candidate and a short two-controller test. Continue other work while live feedback is pending.

## 3. Codify what worked

After the pilot, update the [fighter workflow](../.codex/skills/develop-smash-remix-character/references/new-character.md) with a Base Human path. Capture the per-person settings, source record, build steps and review checklist that actually proved useful. Automate repeatable setup, export and verification. Leave the art direction and signature choice open.

- Record template revision, appearance, optional parts, local overrides and presentation in a per-fighter description. Use a separate output directory for each candidate. Export the model, animations, moves, dependencies and offsets together.
- Prove that a fresh build reproduces the pilot. In an isolated copy, refresh one shared action and confirm the pilot keeps its custom gesture, other local work and bindings. Flag conflicts before overwriting anything.
- Use the second person to test the instructions. If a different body shape requires editing the first person's files, fix the workflow before expanding the queue.

## 4. Delegate without losing ownership

I coordinate the queue, assign at most two workers across all descendants, and own shared changes, resource scheduling, review, integration and commits. Check existing owners and jobs before assigning work. One worker owns one person's complete matched package through revisions. A second can prepare another ready fighter while the first is in review. Run Blender, exports, builds and expensive checks one at a time under the [shared lease](agent-coordination.md).

Each assignment includes the original brief, chosen sources, pinned base, protected details and the first visible test. The worker can change the creative approach and explain why. Return the matched package, preview paths, known weaknesses and next test. I review each at the same camera scale, return weak work for another pass, then integrate **one fighter at a time** so failures are traceable.

### When a special earns its place

Default to shared gameplay and a personal gesture. Try one special when the idea fits immediately, the implementation has a dependable precedent, and the entire move can be exercised. H04's ordinary animation replacement only supports matching clocks. A behavior change needs its own move logic.

Check ground and air versions, startup, hit or miss, interruption, landing, effects, cleanup and restored control. Test repetition and a mirror matchup. If any path is unreliable, keep the experiment separate and ship the working common move with the best gesture. Never hold up the whole list for an optional special.

## 5. Decide what is ready

| Check | Evidence to keep |
| --- | --- |
| Recognizable and appealing | Source and fitted views, selection and HUD at game size, a readable two-player silhouette and a memorable gesture. |
| Natural in motion | Normal-speed review of the installed moves, loops and transitions. Check the largest outfit against the hands, feet and head, both actors in throws, and reach against a short and a tall opponent. Account for inherited specials, defenses, reactions, ledge and item states. Record gaps. |
| Stable offline | Matched files and bindings, valid resources, boot and save checks, memory and roster limits, attack timing, repeated holds and releases, recovery and relevant regression checks. Repeat on the combined roster. |
| Live play | Jack's Project64 and N64 results by build. Try a mirror match, swap sides, interrupt the signature, throw and grab again, recover offstage, finish a round and rematch. Record any crash, freeze or loss of control with its exact trigger. |

A crash or lost control takes priority over new polish. Isolate the failing change and return to the last working candidate while fixing it. If the combined roster reaches a limit, keep finished packages intact and offer clearly labeled test groups with the measured limit. Preserve the existing roster.

Keep [the work log](agent-worklog.md) resumable and [the playtest page](../Playtest/README.md) short. Report which people are integrated, which are pending, which need source material and what to try next. Promote only a qualified combined build, with its version, hash, actual fighter IDs, save settings and fallback. Offline checks and live results remain separate.
