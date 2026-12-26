"""Preflight the playtest fixes, then run the normal scoped pass unless --poses is set."""
import os,sys,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
if __name__=='__main__':
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    blender,prev,v=sys.argv[1:4]
    def run(*args):
        subprocess.run(args,timeout=600,check=True,stdout=sys.stdout,stderr=sys.stderr,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW)
    run(blender,'-b','--threads','2','--factory-startup','--disable-autoexec','--python-exit-code','1','--python',HERE/'author.py','--',prev,v)
    run(sys.executable,HERE/'feedback.py',v,'--poses')
    run(sys.executable,HERE/'floor.py',v,'SPD_START','DSMASH','LANDING_NAIR','LANDING_FAIR')
    run(sys.executable,HERE/'motion.py',v)
    if '--poses' not in sys.argv:
        # pass.py will consume the freshly reopened scene and exports above.
        subprocess.run([sys.executable,'-u',HERE/'pass.py',blender,prev,v],check=True,
                       stdout=sys.stdout,stderr=sys.stderr,timeout=1600,
                       creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW)
