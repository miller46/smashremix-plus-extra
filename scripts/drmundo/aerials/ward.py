"""M07 staging and action rows for the five aerials and five dedicated landings."""
from pathlib import Path
import sys,os,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from scripts.drmundo.movement.core import save,read,files,digest,BLENDER
from scripts.drmundo.combat_data import COMBAT,AERIALS,markers
OUT=ROOT/'artifacts/drmundo/aerials'
LAST=ROOT/'artifacts/drmundo/ground'
WORK=OUT/'workspace'
SRC=LAST/'workspace/extra_characters/DrMundo'
PKG=WORK/'extra_characters/DrMundo'
LANDINGS=tuple('LANDING_'+s for s in AERIALS)
SLOTS={s:209+i for i,s in enumerate(AERIALS+LANDINGS)}
def dest():
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    target=OUT/sys.argv[1]
    target.mkdir(exist_ok=True,parents=True)
    return target
if __name__=='__main__':
    from scripts.build_bomberman_motion29 import stage_workspace
    dest()
    prior=read(LAST/'M06/build.json')
    assert files(SRC)==prior['inputs']==files(ROOT/'extra_characters/DrMundo')
    assert digest(ROOT/'src/InputDelay.asm')==digest(LAST/'workspace/src/InputDelay.asm')==digest(ROOT/'smashremix/src/InputDelay.asm')
    stage_workspace(LAST/'workspace',WORK,SRC.parent/'Bomberman')
    assert files(PKG)==prior['inputs']
    print('Staged M06',len(prior['inputs']))
