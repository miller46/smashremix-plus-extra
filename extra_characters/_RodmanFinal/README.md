# Rodman P8b

[Play and review](../../docs/rodman-court.md) · [Scene](Rodman/rodman.blend) · [Bindings](Rodman/animation_sources.json) · [Checksums](package.json)

P8b is a scoped build. Keep its 150 files together. The original roster slot and the [P5 source](../_RodmanRebound/README.md) stay available. This package reuses that character's original body, head maps, rig, basketball and 21 actions. The scene retains all 36 prior actions. Each new game binding has a corresponding editable `COURT_` action. [Timing](../../scripts/rodman/finish/timing.py) drives both keyed contact markers and moveset commands. [Color export](../../scripts/rodman/finish/colors.py) builds five alternative head lists on the same geometry with local relocations. It requires the exact P5 export before adding that bank.

Use the locked project environment, Blender 5.2 and the original local ROM and Remix dependencies. Choose a fresh version for each build. In PowerShell, from the repository root, use

```powershell
$python = (Resolve-Path '.venv/Scripts/python.exe').Path
$version = 'P90'
& $python -B scripts/heavy_resource.py --timeout 3600 --task "Rodman $version" -- $python -B scripts/rodman/finish/pipeline.py $version 5 verify review build check
```

`verify` reopens this saved package and compares the regenerated resources, including all mixed movement roots. For a new procedural pass, use `author` with another fresh version. It starts from P5. Preserve hand edits separately before regenerating. Both paths operate in `artifacts/rodman/foundation`. The player can compare P5's inherited animations when the original P5 capture is present. Keep the four menu/result rows and the character's attack-change hook together.

To check an already assembled capture again, run `pipeline.py $version 5 check` under the same wrapper. The two-port actor check uses a bounded CPU runner. The optional four-player check `scrimmage.py $version` also needs the local Dream Land fixture in `scripts/check_throw_pair.py`. A fresh scrimmage writes its own folder. Never reset a shared test directory or overwrite an earlier ROM.
