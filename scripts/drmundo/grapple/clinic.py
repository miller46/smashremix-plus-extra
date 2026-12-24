"""M08 isolated staging and common action rows."""
from pathlib import Path
import sys,os,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from scripts.drmundo.movement.core import save,read,files,digest,BLENDER
from scripts.drmundo.grab_data import GRABS,markers,PALM_LOCAL_NATIVE
OUT=ROOT/'artifacts/drmundo/grapple'
LAST=ROOT/'artifacts/drmundo/aerials'
WORK=OUT/'workspace'
SRC=LAST/'workspace/extra_characters/DrMundo'
PKG=WORK/'extra_characters/DrMundo'
SLOTS=dict(GRAB=166,GRAB_PULL=167,THROW_F=169,THROW_B=170)
def dest():
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    target=OUT/sys.argv[1]
    target.mkdir(exist_ok=True,parents=True)
    return target
if __name__=='__main__':
    from scripts.build_bomberman_motion29 import stage_workspace
    dest()
    prior=read(LAST/'M07b/build.json')
    assert files(SRC)==prior['inputs']==files(ROOT/'extra_characters/DrMundo')
    assert digest(ROOT/'src/InputDelay.asm')==digest(LAST/'workspace/src/InputDelay.asm')==digest(ROOT/'smashremix/src/InputDelay.asm')
    stage_workspace(LAST/'workspace',WORK,SRC.parent/'Bomberman')
    assert files(PKG)==prior['inputs']
    print('Staged M07b',len(prior['inputs']))
