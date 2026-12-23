"""Keep the delivered M04 inputs intact while iterating on the next build."""
from core import *
from scripts.build_bomberman_motion29 import stage_workspace
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
OUT.mkdir(exist_ok=True,parents=True)
receipt=read(PRIOR/'M04/build.json')
assert files(SRC)==receipt['inputs']==files(ROOT/'extra_characters/DrMundo')
src=PRIOR/'workspace'
assert digest(ROOT/'src/InputDelay.asm')==digest(src/'src/InputDelay.asm')==digest(src/'smashremix/src/InputDelay.asm')
stage_workspace(src,WORK,src/'extra_characters/Bomberman')
assert files(PKG)==receipt['inputs']
print('Staged M04 and matched',len(receipt['inputs']),'files')
