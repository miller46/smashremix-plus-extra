"""Single leased pipeline, using the locked interpreter and Blender 5.2."""
import os,sys,subprocess,re,shutil
from pathlib import Path
from build_prime import OUT,ROOT,stage,build

def run(version,mode):
    assert os.getenv('BLITZ_HEAVY_LOCK_HELD')=='1' and re.fullmatch('[A-Za-z0-9_-]+',version)
    out=OUT/version
    if mode not in ('baseline','author','reopen','installed'):
        raise ValueError(mode)
    out.mkdir(parents=True,exist_ok=True)
    if (out/'fighters').exists() or (out/'candidate').exists():
        raise FileExistsError('Choose a fresh Optimus version for each build')
    if mode=='installed':
        shutil.copytree(ROOT/'extra_characters/Optimus',out/'fighters/Optimus')
    if mode in ('author','baseline'):
        from prepare import split
        split()
    if mode in ('author','reopen','baseline'):
        with (out/'blender.log').open('wb') as log:
            result=subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe',
                '--background','--factory-startup','--disable-autoexec','--threads','2','--python-exit-code','1',
                '-P','scripts/optimus/export.py','--',version,mode],stdout=log,stderr=subprocess.STDOUT,timeout=250)
        if result.returncode:print((out/'blender.log').read_text(errors='replace')[-1500:])
        result.check_returncode()
    if mode!='installed':
        stage(out)
    if mode in ('author','reopen') and (OUT/'P01').exists():
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from reel import publish
        publish(out)
    build(out,out/'fighters/Optimus')
    if mode!='baseline':
        from check_prime import verify
        verify(out)

if __name__=='__main__':run(*sys.argv[1:])
