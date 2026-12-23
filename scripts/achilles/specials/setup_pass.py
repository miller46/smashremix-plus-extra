"""Stage A02 in a private R43 build workspace and reuse the checked single-fighter build."""
from pathlib import Path
import sys,os,json,shutil,runpy
HERE=Path(__file__).resolve().parent
MOTION=HERE.parent/'motion'
sys.path.insert(0,str(MOTION))
import arms
from arms import ROOT, SOURCE
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
PARENT=arms.DEST
A02=arms.OUT
OUT=arms.OUT.parent/'specials'
WORK=OUT/'workspace'
DEST=WORK/'extra_characters/Achilles'
arms.OUT,arms.WORK,arms.DEST=OUT,WORK,DEST

def stage():
    from scripts.build_bomberman_motion29 import inventory
    assert inventory(PARENT)==json.loads((A02/'A02/build.json').read_bytes())['inputs']
    runpy.run_path(str(MOTION/'build.py'),run_name='__main__')
    shutil.copytree(PARENT,DEST,dirs_exist_ok=True)
    assert inventory(PARENT)==inventory(DEST)

if __name__=='__main__':
    if sys.argv[1]=='stage':stage()
    else:runpy.run_path(str(MOTION/'build.py'),run_name='__main__')
