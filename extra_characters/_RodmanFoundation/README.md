# Rodman P3

[Phase 1 findings and playtest](../../docs/rodman-foundation.md) · [Editable scene](Rodman/rodman.blend) · [Bindings](Rodman/animation_sources.json) · [Export record](Rodman/foundation.json)

This is a scoped candidate. The appender skips the enclosing underscore folder. The standard roster still uses [the R48 package](../Rodman/). The source scene keeps the original actions and rig. New actions use the prefix `COURT_`. The hidden basketball mesh is the source for both the held display and the projectile. Preserve it when editing.

## Repeat the check

From the checkout root, use the locked Python environment, Node and Blender 5.2. Set `BLENDER_EXE` if Blender is installed elsewhere. Pick a fresh P-number for each run. Each command takes one lease. The complete build, captures and preview stay under `artifacts/rodman/foundation`.

```powershell
$python = (Resolve-Path '.venv/Scripts/python.exe').Path
$folder = 'scripts/rodman/foundation'
$version = 'P4'
function Invoke-RodmanCheck([string]$program, [string[]]$parameters) {
    & $python -B scripts/heavy_resource.py --task "Rodman $program $version" --timeout 680 -- $python -B "$folder/$program.py" @parameters $version
    if ($LASTEXITCODE -ne 0) { throw "Rodman $program failed" }
}
Invoke-RodmanCheck stage @('verify')
Invoke-RodmanCheck review
Invoke-RodmanCheck stage @('build')
Invoke-RodmanCheck audit
Invoke-RodmanCheck basketball
Invoke-RodmanCheck courtside
```

`verify` checks the [70 pinned files](package.json), reopens the saved scene and compares all 26 exports. For a new iteration edit [fit.py](../../scripts/rodman/foundation/fit.py) or [stance.py](../../scripts/rodman/foundation/stance.py) and substitute `author` for `verify`. Authoring starts from the pinned R48 scene. It writes only the fresh candidate. Preserve any hand edits separately before regenerating. The local V7 crouch comparison appears when its archived matched export is available.

Keep new source, portrait, model, basketball, clips, bindings and commands together after review. Keep the ROM and review files local.
