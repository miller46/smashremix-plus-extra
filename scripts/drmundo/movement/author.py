"""Bake the M05 movement actions onto the preserved classic rig."""
from pathlib import Path
import sys, bpy, math
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
from acting import pose,ease,beat
from mathutils import Matrix,Vector,Euler
from scripts.blitz_humanoid.profile import load_profile,target
from scripts.blitz_humanoid.rig import runtime_world_matrices
from scripts.blitz_humanoid.export_animation import export_action,_curves
from scripts.drmundo.source_contract import retain_original_ids
from scripts.drmundo.author_signatures import snapshot
from scripts.drmundo.native_recovery import triangles
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1' and Path(bpy.data.filepath)==SRC/'drmundo.blend'
dest=Path(sys.argv[-1])
ref=evidence(SRC)
rows=roots(ref)
profile=load_profile(SRC/'profile.json')
scene=bpy.context.scene
scene.render.fps=60
rig=bpy.data.objects['HumanoidRig']
bones=rig.pose.bones
data=rig.data.bones
retain_original_ids()
original=snapshot(rig)
old_names=set(a.name for a in bpy.data.actions)
assert len(old_names)==61
names=[j['name'] for j in profile['joints']]
animated=[i for i in range(26) if i not in profile['authoring']['immutable_joints']]
rest=[data[name].matrix_local.to_3x3().normalized() for name in names]
head=[data[name].head_local.copy() for name in names]
I=Matrix.Identity(3)
def rot(x=0,y=0,z=0):
    return Euler((x,y,z),'XYZ').to_matrix()

def basis(d,parent,i):
    return (rest[i].transposed()@parent.transposed()@d@rest[i]).to_4x4()

def sample(slot,t):
    rig.animation_data.action=bpy.data.actions['DRMUNDO_'+slot]
    scene.frame_set(t)
    result={i:bones[names[i]].matrix_basis.copy() for i in animated}
    rig.animation_data.action=None
    return result

# Preserve the exact Code Purple exit while adding alternating windmill
# gestures to the existing spread-arms shape. The launch itself stays intact.
recovery=sample('USP_AIR',40)
def panic(t):
    q=t*math.pi/16
    s=math.sin(q)
    k=.5-.5*math.cos(q)
    lead=math.sin(2*q)
    shifts={2:rot(.13*s,.15*k,-.24*s),8:rot(.16*k,-.12*s,.21*k),
        4:rot(-.53*s,-.18*k,.12*k),5:rot(.35*lead),6:rot(.35*s),
        10:rot(-.48*s,.14*k,-.16*k),11:rot(.27*lead),12:rot(-.48*k,.15*lead),
        16:rot(.48*s-.17*k,-.10*k),17:rot(.25*lead),19:rot(.18*s),
        21:rot(-.56*s+.13*k,.12*k),22:rot(-.2*lead),24:rot(-.23*s)}
    result={}
    for i in animated:
        result[i]=basis(shifts.get(i,I),I,i)@recovery[i]
    return result

# Compute heel and toe contact from actual fitted boot vertices. The cuff
# is above a deep, asymmetrical boot. A joint-height test misses toe plants.
model=(SRC/'character.bin').read_bytes()
world=runtime_world_matrices(profile)
inv=Matrix(profile['authoring_to_runtime']).inverted()
soles={}
for j in (19,24):
    addr=target(model,profile['descriptor']['high_offset']+j*44+4)
    vv={tuple(v) for tri in triangles(model,addr) for v,color in tri}
    soles[j]=[inv@(world[j].to_3x3()@Vector(v)) for v in vv]

def offsets(slot,t):
    row=rows.get((slot,t))
    if not row or slot=='RUN_TURN':return Vector((0,0,0))
    x,y,z=row['prospective_pelvis_translation_native']
    return Vector((x,-z,y))*.003

def body(slot,t,n):
    if slot=='FALL_SPECIAL':return panic(t)
    params=pose(slot,t,n)
    def f(k):return params.get(k,0.)
    hip=rot(0,0,f('hip'))
    spine=rot(f('lean'),f('bank'),f('twist'))
    angles={1:hip,2:spine,8:rot(f('nod'),f('tilt'),f('look'))}
    for arm,side,sign in [(4,'l',1),(10,'r',-1)]:
        angles[arm]=rot(f(side.upper()))@rot(0,-sign*f(side+'s'))
        angles[arm+1]=rot(f(side))@rot(0,sign*.035*f(side+'s'))
        angles[arm+2]=rot(f(side+'p'),0,f(side+'roll'))
    bottom=[];ankles={}
    for i,leg,var,sgn in [(16,'left','a',1),(21,'right','b',-1)]:
        pitch=f(leg)
        bend=f('flex')+f(var+'knee')
        angles[i]=rot(pitch,-sgn*f('splay'))
        angles[i+1]=rot(pitch+bend,-sgn*f('splay'))
        angles[i+3]=rot(f(var+'toe'),0,sgn*f('splay')*.58)
        ankle=head[1]+hip@(head[i]-head[1])+angles[i]@(head[i+1]-head[i])+angles[i+1]@(head[i+3]-head[i+1])
        ankles[sgn]=ankle
        bottom.append(ankle.z+min((angles[i+3]@v).z for v in soles[i+3]))
    dz=-min(bottom)+f('float')
    if slot in ('FALL','FALL_AERIAL','JUMP_F','JUMP_B','AIR_JUMP_F','AIR_JUMP_B'):
        dz=dz*(1-ease(t,(0,0),(5,1))) if slot.startswith('JUMP_') else 0.
    # Root2 supplies the airborne flip. Only cancel its old pivot offset.
    shift=Vector((f('shift'),-f('advance'),dz))
    if slot.startswith('WALK') or slot=='RUN':
        sign=f('plant')
        if sign:
            foot=head[19 if sign>0 else 24]
            ankle=ankles[sign]
            lock=f('lock')
            shift.y+=lock*(foot.y+f('target')-ankle.y-shift.y)
            shift.x+=lock*(foot.x+sign*(.071 if slot=='RUN' else .078*abs(f('bank'))/.115)-ankle.x-shift.x)
    turn=rot(0,0,f('yaw'))
    result={}
    for j in profile['joints']:
        i=j['index']
        if i==0:
            angles[i]=I
            continue
        parent=angles[j['parent']]
        d=angles.setdefault(i,parent)
        if i not in animated:continue
        if i==1:
            result[i]=basis(turn@d,I,i)
            result[i].translation=rest[i].transposed()@(turn@(head[i]+shift)-head[i]+offsets(slot,t))
        else:result[i]=basis(d,parent,i)
    if slot=='LANDING_SPECIAL' and t<5:
        for i in (2,4,5,6,8,10,11,12):
            result[i]=recovery[i].lerp(result[i],ease(t,(0,0),(5,1)))
    return result

def bake(slot,n,loop):
    name='DRMUNDO_'+slot
    markers={}
    if name in old_names:
        old=bpy.data.actions[name]
        markers={m.name:m.frame for m in old.pose_markers if m.frame<=n}
        bpy.data.actions.remove(old)
    if slot.startswith('FALL'):markers={'DESCENT':0,'LOOP':n}
    if slot=='LANDING_SPECIAL':markers={'PLANT':0,'ABSORB':5,'SETTLE':n}
    if 'JUMP_' in slot and slot!='JUMP_SQUAT':markers={'TAKEOFF':0,'TUCK':round(n*.48),'FALL_JOIN':n}
    if slot=='IDLE':markers={'INHALE':27,'CHECK_BLADE':88,'DROP_WRIST':121,'LOOP':n}
    if slot.startswith('CROUCH'):markers={'START':0,'END':n}
    poses=[body(slot,t,n) for t in range(n+1)]
    if loop:poses[-1]=poses[0]
    a=bpy.data.actions.new(name);a.use_fake_user=True
    rig.animation_data.action=a
    prev={}
    for t,p in enumerate(poses):
        for i,m in p.items():
            b=bones[names[i]];b.rotation_mode='XYZ'
            angles=m.to_euler('XYZ',prev[i]) if i in prev else m.to_euler('XYZ')
            prev[i]=angles.copy()
            b.rotation_euler=angles
            b.keyframe_insert('rotation_euler',frame=t,group=b.name)
            if i==1:
                b.location=m.translation
                b.keyframe_insert('location',frame=t,group=b.name)
    for k,v in markers.items():a.pose_markers.new(k).frame=v
    for curve in _curves(a):
        for key in curve.keyframe_points:key.interpolation='LINEAR'
    rig.animation_data.action=None
    payload,report=export_action(profile,rig,a,loop=loop)
    print(slot,len(payload),flush=True)
    return payload,report,markers

clips={s:bake(s,n,loop) for s,(action,n,loop) in SLOTS.items()}
rig.animation_data.action=None
for b in bones:b.matrix_basis=Matrix.Identity(4)
scene.frame_set(0)
bpy.context.preferences.filepaths.save_version=0
tmp=dest/'drmundo.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(tmp))
bpy.ops.wm.open_mainfile(filepath=str(tmp),load_ui=False)
rig=bpy.data.objects['HumanoidRig']
assert snapshot(rig)==original and set(a.name for a in bpy.data.actions)==old_names|{'DRMUNDO_'+s for s in CROUCH}
source=read(SRC/'source-manifest.json')
bind=read(SRC/'animation_sources.json')
for s,(payload,report,markers) in clips.items():
    action,n,loop=SLOTS[s]
    saved,_=export_action(profile,rig,bpy.data.actions['DRMUNDO_'+s],loop=loop)
    data=packed(s,saved,ref)
    assert saved==payload and len(data)<51480
    out=PKG/'animations'/(s+'.bin')
    out.write_bytes(data)
    bind['bindings'][s]=dict(action='DRMUNDO_'+s,loop=loop)
    if s in source['air_body_animation_hex']:source['air_body_animation_hex'][s]=saved.hex()
    source['animations'][s]=dict(action='DRMUNDO_'+s,report=report,sha256=digest(out),duration=n,markers=markers)
    if s in source['specials']['actions']:source['specials']['actions'][s]=dict(duration=n,markers=markers)
(PKG/'drmundo.blend').write_bytes(tmp.read_bytes())
save(dest/'binding.json',bind)
save(dest/'draft.json',source)
print('All 23 clips, 64 actions and fitted mesh saved and reopened.',flush=True)
