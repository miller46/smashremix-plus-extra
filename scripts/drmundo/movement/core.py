"""Movement definitions and the classic fighter's native animation layout."""
from pathlib import Path
import json, os, sys, hashlib

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
OUT=ROOT/'artifacts/drmundo/movement'
PRIOR=ROOT/'artifacts/drmundo/specials'
SRC=PRIOR/'workspace/extra_characters/DrMundo'
WORK=OUT/'workspace'
PKG=WORK/'extra_characters/DrMundo'
BLENDER=Path('C:/Program Files/Blender Foundation/Blender 5.2/blender.exe')

def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def files(pkg):
    return {f.relative_to(pkg).as_posix():digest(f) for f in sorted(pkg.rglob('*')) if f.is_file()}

def read(f):
    return json.loads(f.read_bytes())

def save(f,d):
    f.write_text(json.dumps(d,indent=2)+'\n',encoding='utf-8',newline='\n')

def evidence(pkg):
    return read(pkg/'classic-integration.json')['air_motion_overlay']['reviewed_evidence']

SLOTS={
    'IDLE':(10,144,True),
    'WALK_SLOW':(11,85,True),'WALK_MEDIUM':(12,95,True),'WALK_FAST':(13,64,True),
    'DASH':(15,29,False),'RUN':(16,20,True),'RUN_BRAKE':(17,30,False),
    'TURN':(18,12,False),'RUN_TURN':(19,28,False),
    'JUMP_SQUAT':(20,11,False),'JUMP_F':(22,35,False),'JUMP_B':(23,40,False),
    'AIR_JUMP_F':(24,50,False),'AIR_JUMP_B':(25,35,False),
    'FALL':(26,32,True),'FALL_AERIAL':(27,32,True),
    'CROUCH':(28,8,False),'CROUCH_IDLE':(29,80,True),'CROUCH_END':(30,10,False),
    'LANDING_LIGHT':(31,11,False),'LANDING_HEAVY':(32,11,False),
    'FALL_SPECIAL':(58,32,True),'LANDING_SPECIAL':(59,22,False)
}
CROUCH={'CROUCH':'NATIVE_05F8','CROUCH_IDLE':'NATIVE_05F9','CROUCH_END':'NATIVE_05FA'}
MIXED={'RUN_TURN':0x40000000,'JUMP_B':0x80000000,'AIR_JUMP_B':0x80000000}
def packed(slot,body,ref):
    if slot not in MIXED:return body
    from scripts.drmundo.air_layout import native_clip
    return native_clip(slot,body,ref['reference'])

def roots(ref):
    return {(r['slot'],r['tick']):r for r in ref['phase']['root_rows'] if r['initial_facing']==1}
