# Character workflow for Smash Remix +EXTRA

Start with a fighter you can select, play, and bring back for a second match. Keep the source, export, and test result together at every checkpoint.

[Codex skill](../.codex/skills/develop-smash-remix-character/SKILL.md) · [Complete new-fighter procedure](../.codex/skills/develop-smash-remix-character/references/new-character.md) · [Motion review](../.codex/skills/develop-smash-remix-character/references/motion-quality.md) · [R50 full roster](unified-r50.md)

## Set up a checkout

Use a local Windows drive with Git, Python 3.12 or later and Pipenv. For source edits, use the Blender version documented by the fighter's pipeline. From PowerShell in a new clone, run the following once.

```powershell
git submodule update --init --recursive
$env:PIPENV_VENV_IN_PROJECT = "1"
python -m pipenv sync
```

Supply your own unmodified Super Smash Bros. USA ROM at `smashremix/roms/ssb.rom`. Keep the pinned submodule and lockfile. Check `git status --short` before working. The appender recreates `build/` and generates `src/`. Keep the canonical `InputDelay.asm` from the submodule.

For Codex, open the repository root so it can read [AGENTS.md](../AGENTS.md) and the [skill directory](../.codex/skills/develop-smash-remix-character/). Keep the references, scripts, and agent configuration with the skill. A useful first request is `$develop-smash-remix-character Resume Blitz. Check the wrap tackle against a short fighter, then give me a scoped build.` The rest of this guide also works without Codex.

## Choose one match outcome

Read the [fighter briefs](../NEW_CHARACTERS.md), [playtest priorities](../CHARACTER_PRIORITIES.md), and [current handoff](agent-worklog.md). Pick one observable result, such as grabbing a crouching opponent from either side and releasing them exactly once. Record a baseline ROM, stage, opponents, spacing and move. Protect other people's edits by assigning one owner to each fighter's complete package.

## Get the fighter into a match

1. **Fit the supplied model.** Keep the original assets and provenance. Compare front and side views of the source and the fitted model at the same scale. Check silhouette, feet on the floor, joint hierarchy, hand attachments, texture bounds and costume differences. Record any missing source.
2. **Build a playable baseline.** Start with a compatible rig and action layout. Bind idle, walk, dash, jump, fall, landing, shield, damage, ledge, recovery, grab, throws and respawn. Verify select, entry, a stock loss, results and rematch before spending time on small details.
3. **Author the moves.** Define startup, active frames, contact, recovery and interruption. Put each hitbox on a joint that follows the striking part. Check the packed pose at the first and last active frame, in both facings, against short and tall targets. For throws, follow the catch, pull, hold, release, victim velocity, cleanup and next input. For specials, check ground and air entries, landing, missed hits and interrupted effects.
4. **Watch motion in sequence.** Review full-speed playback and frame steps. Check weight transfer, planted feet, anticipation, follow-through and transitions back to idle. Compare against the last delivered version with the same camera. Record the actions reviewed, a visual verdict and anything unseen.
5. **Complete presentation.** Check the portrait, name, team colors, announcer, entrance, taunts, victory, defeat and results poses. Try a mirror pick, then change costumes and rematch.

The [file format guide](../extra_characters_guide.md) covers the character config and resources. The [package map](character-consolidation.md) identifies the source and exporter for each rig. Keep the scene, rig, profile, action bindings, model, animation binaries, moves and presentation from a single revision. Re-export them together after a source edit.

## Build and check one fighter

Run the matching wrapper from the repository root. For example, these two commands exercise different parts of the Blitz workflow. Choose one per build.

```powershell
# Compile the existing matched export
.\scripts\build-blitz.ps1 -SkipExport

# Export from the Blitz scene and compile
.\scripts\build-blitz.ps1
```

[Boris](../scripts/build-boris.ps1), [Skellington](../scripts/build-skellington.ps1) and [Blitz](../scripts/build-blitz.ps1) have separate pipelines. Their wrappers acquire the shared resource lease. For a different package, follow [scoped builds](../.codex/skills/develop-smash-remix-character/references/build.md). Serialize heavy jobs through one wrapper and keep the locked environment.

Check the exit code, ROM creation time, `Added Character` line and the ID reported by that exact build. Verify model and animation bytes, action callbacks, file references and memory bounds. Save the ROM, symbols, input hashes and test notes together outside Git. Use [runtime triage](../.codex/skills/develop-smash-remix-character/references/runtime-triage.md) if selection hangs, geometry disappears or a transition faults.

## Integrate and hand off

Use the [unified roster procedure](unified-r50.md) to reproduce the R50 baseline. A scoped ID can change in a full roster. On a new revision, update the chosen inputs, regenerate the roster, and verify actual IDs, file tables, SFX, shared patches, previews, throws and Tag Team transitions. Include a four-player stress case. Keep the last qualified cartridge available until the new one passes.

Give the tester a filename, save profile, fighter IDs, a short match sequence and expected behavior. Record offline checks, Project64 results and physical N64 results separately. Commit the source, matched fighter resources and instructions. Leave ROMs, save data, captures, logs, generated workspaces and Blender backups local.
