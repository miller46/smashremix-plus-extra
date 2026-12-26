"""Build editable Red Cyclone scene and export the reopened rig, body, actions and events together."""
import sys,os,json,shutil,hashlib,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human'),str(Path(__file__).parent)]
from scene import *
from scripts.blitz_humanoid.export_model import export_model
from scripts.blitz_humanoid.rig import create_rig
from scripts.zangief.signature_data import TIMINGS
from scripts.zangief import create_source
from body_fit import mesh
from polish import Actor,curve,READY
from mathutils import Vector as V
D=ROOT/'artifacts/zangief/cyclone'
OLD=D/'old'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def body(rig,out,pkg):
    donor=D/'donor'
    m,b,report=export_model(PROFILE,rig,(donor/'main.bin').read_bytes(),(donor/'character.bin').read_bytes())
    assert len(b)<0x3fffc
    (pkg/'main.bin').write_bytes(m);(pkg/'character.bin').write_bytes(b)
    solids=report.pop('packed_triangles')
    soles={j:[list(pt) for tri in solids if tri['joint']==j for pt in tri['vertices']] for j in (19,24)}
    save_json(out/'soles.json',soles)
    save_json(pkg/'export-manifest.json',dict(character='Zangief',model=report,source_blend_sha256=sha(pkg/'zangief.blend')))
    print('Packed',len(b),len(solids),flush=True)
    return soles
def fit(out,pkg):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig=create_rig(PROFILE);rig.animation_data_create()
    scene=bpy.context.scene;scene.render.fps=60;scene.frame_start=0
    scene['character']='Zangief';scene['source_credit']='CadNav.com model 22670. Original game and ripper unverified.'
    create_source.PACKAGE=pkg
    report=mesh(PROFILE,rig,out)
    save_json(pkg/'model-import.json',report)
    rig=save(pkg/'zangief.blend')
    body(rig,out,pkg)
from contextlib import contextmanager

@contextmanager
def throw_channels(k):
    # Allow authored rotation of the carry joint on just the two throws.
    # Bind translation, hierarchy and all other clips keep the normal locks.
    locks=PROFILE['authoring']['immutable_joints']
    try:
        if k in ('THROW_F','THROW_B'):
            PROFILE['authoring']['immutable_joints']=[j for j in locks if j!=25]
        yield
    finally:
        PROFILE['authoring']['immutable_joints']=locks

def run():
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    version=sys.argv[-1]
    out=D/version;pkg=out/'Zangief'
    out.mkdir(exist_ok=False)
    shutil.copytree(OLD,pkg)
    stage=int(version[1:3])
    from wrestling import perform, Wrestler, flow
    from roots import root_values
    if stage==1:
        fit(out,pkg)
        rig=bpy.data.objects['HumanoidRig']
        with bpy.data.libraries.load(str(OLD/'zangief.blend'),link=False) as (src,dst):
            dst.actions=[k for k in src.actions if k.startswith('ZANGIEF_')]
        for action in dst.actions:action.use_fake_user=True
    else:
        previous=D/sys.argv[-2]
        shutil.copytree(previous/'Zangief',pkg,dirs_exist_ok=True)
        shutil.copyfile(previous/'soles.json',out/'soles.json')
        rig=load(pkg/'zangief.blend')
    actor=Wrestler(PROFILE,rig,json.loads((out/'soles.json').read_bytes()))
    scene=bpy.context.scene
    base=json.loads((BASE/'bindings.json').read_bytes())
    with bpy.data.libraries.load(str(LIBRARY),link=False) as (src,dst):
        dst.actions=[e['action'] for e in base.values()]
    durations={k:int(act.frame_range[1]) for k,act in zip(base,dst.actions)}
    loops={k:e['loop'] for k,e in base.items()}
    for k,(n,m) in TIMINGS.items():durations[k]=n;loops[k]=k=='FALL_SPECIAL'
    for k in ('CROUCH_WAIT','CROUCH_DOWN','CROUCH_UP','TILT_F','TILT_F_LOW','TILT_F_HIGH','TILT_U','TILT_D'):loops[k]=k=='CROUCH_WAIT'
    durations.update(FSMASH_HIGH=44,FSMASH_LOW=44)
    first=1 if stage==1 else min(stage,int(sys.argv[-2][1:3])+1)
    if stage>=3:
        durations.update(SKY_GROUND=43,SKY_AIR=43,LARIAT_AIR=34)
        for key,on,off in [('LARIAT_GROUND',8,32),('LARIAT_AIR',8,22),('SKY_GROUND',6,18),('SKY_AIR',6,18)]:
            TIMINGS[key]=(durations[key],dict(HIT_ON=on,HIT_OFF=off))
    if stage>=5:
        for key in ('CROUCH_DOWN','CROUCH_WAIT','CROUCH_UP','TILT_F','TILT_F_HIGH','TILT_F_LOW','TILT_U','TILT_D'):
            if 'ZANGIEF_'+key in bpy.data.actions:bpy.data.actions.remove(bpy.data.actions['ZANGIEF_'+key])
            (pkg/'animations'/(key+'.bin')).unlink(missing_ok=True)
        for name in ('ground-kit-source.json','capture-attachment-source.json','tilt_data.asm'):
            (pkg/name).unlink(missing_ok=True)
    for k,n in durations.items():
        if not any(selected(k,step) for step in range(first,stage+1)):continue
        print('Author',k,n,flush=True)
        poses=[]
        for t in range(n+1):
            pose=perform(actor,k,t,n)
            if k=='AIR_JUMP_B':
                pivot=Vector(root_values(k,n+1)[t][3:6])
                pose['pelvis'].translation -= actor.inverse[1].to_3x3() @ pivot
            poses.append(pose)
        if loops.get(k,False):poses[-1]=poses[0]
        if k in ('SPD_HOLD','SPD_RECOVERY','SPD_START','SPD_AIR_WHIFF','DSMASH','FAIR','THROW_B','THROW_F','MENU_VICTORY_2','TAUNT','DASH_ATTACK','NAIR','BAIR','DAIR'):actor.untwist(poses)
        if stage>=9:flow(actor,poses)
        name='ZANGIEF_'+k
        if name in bpy.data.actions:bpy.data.actions.remove(bpy.data.actions[name])
        with throw_channels(k):a=key_clip(rig,name,poses)
        for key,frame in TIMINGS.get(k,(0,{}))[1].items():a.pose_markers.new(key).frame=frame
    for act in dst.actions:bpy.data.actions.remove(act)
    sample(rig,scene,bpy.data.actions['ZANGIEF_IDLE'],0)
    scene.frame_end=durations['IDLE']
    rig=save(pkg/'zangief.blend')
    body(rig,out,pkg)
    shared=out/'shared';shared.mkdir()
    info={}
    for act in sorted(bpy.data.actions,key=lambda a:a.name):
        k=act.name.removeprefix('ZANGIEF_')
        if k not in durations and not (pkg/'animations'/(k+'.bin')).exists():continue
        print('Export',k,flush=True)
        with throw_channels(k):info[k]=export_motion(rig,act,k,loops.get(k,False),shared)
        shutil.copyfile(shared/(act.name+'.bin'),pkg/'animations'/(k+'.bin'))
    assert not {p.stem for p in (pkg/'animations').glob('*.bin')}-set(info)
    save_json(pkg/'animation_sources.json',info)
    print('Saved and replayed',len(info),'clips')
def selected(k,stage):
    if stage==1:return k.startswith('SPD_') or k in ('IDLE','WALK_SLOW','WALK_MEDIUM','WALK_FAST','CROUCH','CROUCH_END','CROUCH_IDLE','DASH','RUN','RUN_BRAKE','TURN','RUN_TURN')
    if stage==2:return k.startswith(('THROW_','GRAB'))
    if stage==3:return k.startswith(('SKY_','LARIAT_','SPD_')) or k in ('FALL_SPECIAL','LANDING_SPECIAL')
    if stage==4:return k.startswith(('JUMP','AIR_JUMP')) or k in ('LANDING_HEAVY','LANDING_LIGHT','FALL','FALL_AERIAL')
    if stage==5:return k.startswith(('FTILT','JAB','FSMASH')) or k in ('DTILT','UTILT','USMASH','DSMASH','DASH_ATTACK')
    if stage==6:return k.removeprefix('LANDING_') in ('FAIR','NAIR','BAIR','UAIR','DAIR')
    if stage==7:return k.startswith(('MENU_','ENTRY_')) or k in ('TAUNT','DTILT','DSMASH','SPD_HOLD','SPD_RECOVERY','THROW_B','LANDING_SPECIAL')
    if stage==8:return k in ('DTILT','DSMASH','FAIR','LANDING_SPECIAL','LANDING_NAIR','LANDING_DAIR','MENU_SELECTED','MENU_VICTORY_1','MENU_VICTORY_2','ENTRY_START')
    if stage==9:return k.startswith(('SKY_','LARIAT_','FSMASH')) or k in ('ENTRY_START','MENU_VICTORY_1','NAIR','DAIR','UAIR','LANDING_SPECIAL','USMASH','FTILT_HIGH','THROW_F','THROW_B','GRAB_PULL','SPD_HOLD','SPD_RECOVERY','DTILT','DSMASH','FAIR','LANDING_FAIR')
    if stage==10:return k in ('SPD_START','SPD_AIR_WHIFF','DSMASH','FAIR','NAIR','LANDING_NAIR')
    return False
if __name__=='__main__':run()
