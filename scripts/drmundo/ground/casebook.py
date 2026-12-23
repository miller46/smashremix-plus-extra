"""Dr. Mundo M06. Data for the 17 finite attacks and their common action routes."""
from pathlib import Path
import sys,os,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from scripts.drmundo.movement.core import save,read,files,digest,BLENDER
from scripts.drmundo.dash_data import native_clip,split_body
OUT=ROOT/'artifacts/drmundo/ground'
LAST=ROOT/'artifacts/drmundo/movement'
WORK=OUT/'workspace'
SRC=LAST/'workspace/extra_characters/DrMundo'
PKG=WORK/'extra_characters/DrMundo'
SLOTS={
    'JAB_1':(190,), 'JAB_2':(191,), 'DASH_ATTACK':(192,),
    'FTILT_HIGH':(193,), 'FTILT_MID_HIGH':(194,), 'FTILT':(195,), 'FTILT_MID_LOW':(196,), 'FTILT_LOW':(197,),
    'UTILT':(199,), 'DTILT':(201,), 'FSMASH_HIGH':(202,), 'FSMASH_MID_HIGH':(203,),
    'FSMASH':(204,), 'FSMASH_MID_LOW':(205,), 'FSMASH_LOW':(206,), 'USMASH':(207,), 'DSMASH':(208,)}
def alias(slot):
    return slot.replace('_MID_','_')
def pack(body,meta):
    dash=meta['dash_authoring']
    return native_clip(body,bytes.fromhex(dash['original_root_script_hex']),dash['native_reference'])
def marks(meta,slot):
    return dict(meta['animations'][slot]['markers'])
def dest():
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    target=OUT/sys.argv[1]
    target.mkdir(exist_ok=True,parents=True)
    return target
if __name__=='__main__':
    from scripts.build_bomberman_motion29 import stage_workspace
    dest()
    prior=read(LAST/'M05/build.json')
    assert files(SRC)==prior['inputs']==files(ROOT/'extra_characters/DrMundo')
    assert digest(ROOT/'src/InputDelay.asm')==digest(LAST/'workspace/src/InputDelay.asm')==digest(ROOT/'smashremix/src/InputDelay.asm')
    stage_workspace(LAST/'workspace',WORK,SRC.parent/'Bomberman')
    assert files(PKG)==prior['inputs']
    print('Staged M05',len(prior['inputs']))
