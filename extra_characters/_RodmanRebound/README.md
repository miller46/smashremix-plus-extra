# Rodman P5

[Phase 2 review](../../docs/rodman-rebound.md) · [Editable scene](Rodman/rodman.blend) · [Bindings](Rodman/animation_sources.json) · [Export record](Rodman/foundation.json)

This scoped candidate starts from the saved [P3 package](../_RodmanFoundation/README.md). The standard roster still uses the original Rodman folder. Keep all [71 package inputs](package.json) together. The five revised actions have the prefix `COURT_` and preserve the old event markers. The new floor callback is local to the dunk descriptor.

Use the PowerShell function and locked dependencies in the [P3 repeat instructions](../_RodmanFoundation/README.md). Choose a fresh version for each run. Keep the same order so the viewer can read the recorded ball flight.

```powershell
$version = 'P6'
Invoke-RodmanCheck stage @('verify-ball')
Invoke-RodmanCheck review
Invoke-RodmanCheck stage @('build')
Invoke-RodmanCheck audit
Invoke-RodmanCheck basketball
Invoke-RodmanCheck courtside
```

To iterate, use `author-ball` in place of `verify-ball`. It starts from the unchanged P3 rig and uses [shooting.py](../../scripts/rodman/foundation/shooting.py) and [rebound.asm](../../scripts/rodman/foundation/rebound.asm). Preserve hand edits before regenerating. Save a new matched candidate after review.
