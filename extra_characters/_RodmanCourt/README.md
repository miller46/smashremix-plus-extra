# Rodman P10 · hardwood

This is a separate source checkpoint for [the P10 playtest](../../docs/rodman-polish.md). Keep the 150 inputs in `Rodman/` together. `package.json` records SHA-256 for each one, including the rigged scene, editable actions, bindings, unchanged profile, model, projectile, audio, artwork and runtime scripts. The 34 revised actions use the `COURT_P9_` prefix from the first review export. P10 includes the second pass on impact, dash, landing, tilts, aerials and selection.

The source is the supplied [P8b fighter](../_RodmanFinal/README.md). The old `BOXOUT` action and file names still address Down B for compatibility. The animation and hit events now implement the slam. Stock model size, movement, throw damage and Up B rebound rules stay in place. The standard name generator supplies both plates.

The announcer comes from the US N64 Hangtime backup supplied in this workspace. [The importer](../../scripts/rodman/polish/call.py) validates SHA-256 `6e1304d5bf8922a652f4063f9d26120ac8c3e9af2a5f8a4f4bc733cf003edf83` before reading sequence 471 and just the two player-name samples, 783 and 784. The second note follows the first by 306 ticks at 192 PPQ and 200 BPM. The converted clip uses an 8 kHz source interpretation and 16 kHz playback. It contains the original two speech recordings. The cartridge and build outputs remain local. The recording itself establishes the call. The voice artist was not independently identified.

## Reopen and test

Run from the checkout root in PowerShell with the locked environment, Blender 5.2 and the local base game in place. Use an unused P-number for each new directory. The comparison also uses the matching P8b body tracks under `artifacts/rodman/foundation/P8b/bodies`. Recreate them with the phase 5 verification path if necessary. Run one command at a time.

```powershell
$python = (Resolve-Path .venv/Scripts/python.exe).Path
& $python -B scripts/heavy_resource.py --task 'Rodman P11 verification' --timeout 8200 -- $python -B scripts/rodman/finish/pipeline.py P11 6 verify review build check
& $python -B scripts/heavy_resource.py --task 'Rodman P11 match' --timeout 8200 -- $python -B scripts/rodman/finish/replay.py P11 game
```

Verification reads the saved audio. To author again from P8b, set `HANGTIME_US` to the local US backup and replace `verify` with `author` using another folder. The match uses the checkout's Dream Land fixture in `scripts/check_throw_pair.py`. See [the player](../../artifacts/rodman/foundation/P10/index.html) for all motions and [the playtest notes](../../docs/rodman-polish.md) for limitations.
