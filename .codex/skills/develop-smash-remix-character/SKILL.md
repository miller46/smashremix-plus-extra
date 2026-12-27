---
name: develop-smash-remix-character
description: Build or finish a Smash Remix +EXTRA fighter in this repository. Use for a full pass from concept to playtest, resuming a fighter, playtest feedback, focused model, move or animation work, motion review, scoped builds, fighter IDs, resource-list hangs and runtime model triage.
---

# Develop a Smash Remix character

Start with the [character workflow](../../../docs/character-workflow.md) for a fresh checkout, the first playable checkpoint, and full-roster handoff. Use the [R50 instructions](../../../docs/unified-r50.md) to reproduce the integrated playtest from Git.

Treat a build as compilation evidence, not gameplay evidence. Keep package
changes inside `extra_characters/<name>` unless the requested feature truly
requires shared runtime support.

## Choose the scope

> $develop-smash-remix-character Full pass on [fighter]. [Optional brief or first priority.]

- **Full pass** or an equivalent request to build or finish the whole fighter.
  Follow [the full pass](references/full-pass.md) through successive playable
  checkpoints. Keep going between them without waiting for another prompt.
- **Resume [fighter]**. Recover the last agreed scope, matched source and next
  test from the fighter's notes and [work log](../../../docs/agent-worklog.md).
  If that assignment was a [full pass](references/full-pass.md), continue it.
- **One group or fix**. Use the [same review loop](references/full-pass.md#one-pass)
  for just that outcome and its regressions.
- **Plan only**. Propose choices, sequence and the first playable test.
  Leave the package and builds alone.

Read the latest brief in [NEW_CHARACTERS.md](../../../NEW_CHARACTERS.md) and
[playtest priorities](../../../CHARACTER_PRIORITIES.md) for this fighter.
Follow Jack's latest direction. For a new fighter or rebuild, use the
[source and baseline checklist](references/new-character.md). Keep one owner
for the matched package under the [coordination rules](../../../docs/agent-coordination.md).

## Catch recurring playtest problems

Use the [recurring checks](references/full-pass.md#recurring-playtest-checks)
as you design and review each group. On a full pass, give each B move,
offstage recovery and down smash an explicit verdict before recommending
the build. Check whether ordinary attacks land, big hits move P2 and falls
stay animated after jumps and Up B. On a focused job, apply only the
relevant checks and regressions.

Prioritize crashes, lost control and repeated reports. Then fix what two
people will notice in a stock. Keep convincing shared work. A move can pass
a technical check and still need a different design.

## Review motion quality

Use the [fighter polish checklist](../../../docs/fighter-polish-checklist.md)
to plan match situations and interpret player feedback. Follow inputs through
the return of control. Pick the most revealing checks for the user's playtest.

Use the dedicated [motion quality pass](references/motion-quality.md) during
animation refinement and before calling a fighter polished. It covers every
move family, everyday movement, and transitions. Review changed groups as work
progresses, then account for the whole fighter. Independently identify weak
acting and refine clear problems within the authorized scope. Record inspected
actions, evidence, artistic verdicts and gaps; sampled or technically valid
animations do not clear unreviewed motion. Keep gameplay acceptance separate.

## Build and verification

1. Run `git status --short`. Preserve unrelated and untracked work.
2. Confirm `src/InputDelay.asm` matches `smashremix/src/InputDelay.asm` unless a
   test explicitly requires a temporary harness.
3. Read [references/build.md](references/build.md). Use the package's scoped
   build path with the existing locked environment and shared resource lease.
   Routine builds must not install or upgrade dependencies.
4. Use the fighter ID printed by that build. Never reuse an ID from an older
   build or document.
5. The user runs Project64 manually. Supply the exact candidate, current fighter
   ID, matching evidence, and a short gameplay checklist. Record live results
   separately from offline/build checks; continue independent offline work while
   manual acceptance is pending. Read [references/emulator.md](references/emulator.md)
   only when needed and apply the repository's manual-operation rule.
6. Restore temporary harness changes from the canonical file, rebuild, and
   verify the clean ROM before reporting completion.

## Decision points

- For a build hang or package-injection problem, read
  [references/build.md](references/build.md).
- For emulator control or live action testing, read
  [references/emulator.md](references/emulator.md).
- For GoldenEditor import work, read
  [references/goldeneditor.md](references/goldeneditor.md).
- For relocation, skeleton, or hidden-part faults, read
  [references/runtime-triage.md](references/runtime-triage.md).

## Integrity rules

- Keep `main.bin`, `character.bin`, dependency lists, and config offsets as a
  matched set.
- Use `0x3FFFC` for a binary with no resource list. An offset of zero can loop
  forever when zero points back to itself.
- Do not solve malformed character data by weakening shared runtime checks.
- Do not claim a custom model or move works without a live emulator result.
- Do not commit ROMs, logs, screenshots, generated build trees, editor
  backups, or experimental donor assets.
