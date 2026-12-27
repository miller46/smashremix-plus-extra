"""One heavy lease per candidate, including Blender, previews, build and ROM checks."""
import os
import re
import subprocess
import sys
from source import ROOT, PKG, WORK

assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
version,mode=sys.argv[1:3]
assert re.fullmatch('J[0-9]+[a-z]?',version)
out=WORK/version
out.mkdir(exist_ok=True,parents=True)
if (out/'candidate/build.json').exists():raise FileExistsError(version)
if mode!='install':
    with (out/'scene.log').open('wb') as log:
        result=subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe',
            '-b','--threads','2','--factory-startup','--disable-autoexec','--python-exit-code','1',
            '--python','scripts/jim/scene.py','--',mode,version],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=360)
    if result.returncode:print((out/'scene.log').read_text(errors='replace')[-1500:])
    result.check_returncode()
if mode=='style':
    sys.path[:0]=[str(ROOT),str(ROOT/'scripts')]
    from moves import normals
    normals()
if not (PKG/'sounds/zap.aifc').exists():
    import sound
    sound.master()
subprocess.run([sys.executable,'-B','-u','scripts/jim/candidate.py',version],cwd=ROOT,check=True,timeout=900)
if '--battle' in sys.argv:
    with (out/'battle.log').open('wb') as log:
        result=subprocess.run([sys.executable,'-B','-u','scripts/jim/battle.py',version],
            cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=1100)
    print((out/'battle.log').read_text(errors='replace')[-900:],flush=True)
    result.check_returncode()
