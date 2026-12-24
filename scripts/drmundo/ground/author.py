"""Bake grounded attacks, aerials and grabs onto the same fitted classic rig."""
from pathlib import Path
import sys, bpy, math
sys.path.insert(0,str(Path(__file__).resolve().parent))
from casebook import *
if '--grapple' in sys.argv:
    from scripts.drmundo.grapple.clinic import SLOTS,SRC,PKG
    from scripts.drmundo.grapple.acting import pose
    SLOTS=(*SLOTS,'GRAB_HOLD')
    AERIALS=()
elif '--aerials' in sys.argv:
    from scripts.drmundo.aerials.ward import SLOTS,SRC,PKG,AERIALS
    from scripts.drmundo.aerials.acting import pose
else:
    from rounds import pose
    AERIALS=()
from mathutils import Matrix,Vector,Euler
from scripts.blitz_humanoid.profile import load_profile,target
from scripts.blitz_humanoid.rig import runtime_world_matrices
from scripts.blitz_humanoid.export_animation import export_action,_curves
from scripts.drmundo.source_contract import retain_original_ids
from scripts.drmundo.author_signatures import snapshot
from scripts.drmundo.native_recovery import triangles
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1' and Path(bpy.data.filepath)==SRC/'drmundo.blend'
dest=Path(sys.argv[-1])
source=read(SRC/"source-manifest.json")
if '--grapple' in sys.argv:
    source['animations']['GRAB_HOLD']=dict(markers=dict(END=60))
profile=load_profile(SRC/'profile.json')
scene=bpy.context.scene
scene.render.fps=60
rig=bpy.data.objects['HumanoidRig']
bones=rig.pose.bones
data=rig.data.bones
retain_original_ids()
original=snapshot(rig)
old_names=set(a.name for a in bpy.data.actions)
assert len(old_names)==len(source['animations'])+1-int('--grapple' in sys.argv)
names=[j['name'] for j in profile['joints']]
animated=[i for i in range(26) if i not in profile['authoring']['immutable_joints']]
rest=[data[name].matrix_local.to_3x3().normalized() for name in names]
head=[data[name].head_local.copy() for name in names]
I=Matrix.Identity(3)
def rot(x=0,y=0,z=0):
    return Euler((x,y,z),'XYZ').to_matrix()

def basis(d,parent,i):
    return (rest[i].transposed()@parent.transposed()@d@rest[i]).to_4x4()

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

def body(slot,t,n):
    params=pose(slot,t,n)
    def f(k):return params.get(k,0.)
    hip=rot(0,0,f('hip'))
    spine=rot(f('lean'),f('bank'),f('twist'))
    angles={1:hip,2:spine,8:rot(f('nod'),f('tilt'),f('look'))}
    for arm,side,sign in [(4,'l',1),(10,'r',-1)]:
        angles[arm]=rot(0,0,f(side+'yaw'))@rot(f(side.upper()))@rot(0,-sign*f(side+'s'))
        angles[arm+1]=rot(0,0,f(side+'bend'))@rot(f(side))@rot(0,sign*.035*f(side+'s'))
        angles[arm+2]=rot(0,0,f(side+'yawp'))@rot(f(side+'p'),f(side+'bank'),f(side+'roll'))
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
    # A stepped front knee used to suspend that boot through contact.
    # Roll the pelvis about the hip line until both soles bear weight.
    # Preserve the small lift on the moving leg during the step itself.
    if slot!='DASH_ATTACK' and f('support'):
        span=head[16].x-head[21].x
        roll=math.asin(max(-.54,min(.54,(bottom[0]-bottom[1]-f('stride'))/span)))*f('support')
        angles[1]=hip@rot(0,roll)
        for index,(i,sign) in enumerate(((16,1),(21,-1))):
            correction=(angles[1]-hip)@(head[i]-head[1])
            ankles[sign]+=correction
            bottom[index]+=correction.z
    # Flight height belongs to the engine. Only ground poses solve the sole.
    dz=f('float') if slot in AERIALS else -min(bottom)+f('float')
    shift=Vector((f('shift'),-f('advance'),dz))
    # Keep one boot planted as the striking side steps through. Boot contact
    # comes from the actual toe mesh. The dash carrier supplies world travel.
    plant=f('plant')
    if plant:
        sign=1 if plant>0 else -1
        ankle=ankles[sign]
        foot=head[19 if sign==1 else 24]
        for k in (0,1):
            shift[k]+=abs(plant)*(foot[k]-ankle[k]-shift[k])
    result={}
    for joint in profile['joints']:
        i=joint['index']
        if i==0:
            angles[i]=I
            continue
        parent=angles[joint['parent']]
        d=angles.setdefault(i,parent)
        if i not in animated:continue
        result[i]=basis(d,parent,i)
        if i==1:result[i].translation=rest[i].transposed()@shift
    return result

def bake(slot,n):
    name='DRMUNDO_'+slot
    markers=marks(source,alias(slot))
    if name in old_names:bpy.data.actions.remove(bpy.data.actions[name])
    loop=False
    poses=[body(slot,t,n) for t in range(n+1)]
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

clips={s:bake(s,marks(source,alias(s))['END']) for s in SLOTS}
rig.animation_data.action=None
for b in bones:b.matrix_basis=Matrix.Identity(4)
scene.frame_set(0)
bpy.context.preferences.filepaths.save_version=0
tmp=dest/'drmundo.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(tmp))
bpy.ops.wm.open_mainfile(filepath=str(tmp),load_ui=False)
rig=bpy.data.objects['HumanoidRig']
assert snapshot(rig)==original and set(a.name for a in bpy.data.actions)==old_names|{'DRMUNDO_'+s for s in SLOTS}
bind=read(SRC/'animation_sources.json')
for s,(payload,report,markers) in clips.items():
    saved,_=export_action(profile,rig,bpy.data.actions['DRMUNDO_'+s],loop=False)
    data=pack(saved,source) if s=='DASH_ATTACK' else saved
    assert saved==payload and len(data)<51480
    if s=='GRAB_HOLD':
        del source['animations'][s]
        source['grapple']=dict(hold=dict(action='DRMUNDO_GRAB_HOLD',report=report,
            markers=markers,data=data.hex()))
        continue
    if s=='DASH_ATTACK':source['dash_body_animation_hex']=saved.hex()
    out=PKG/'animations'/(s+'.bin')
    out.write_bytes(data)
    bind['bindings'][s]=dict(action='DRMUNDO_'+s,loop=False)
    source['animations'][s]=dict(action='DRMUNDO_'+s,report=report,sha256=digest(out),duration=markers['END'],markers=markers)
(PKG/'drmundo.blend').write_bytes(tmp.read_bytes())
save(dest/'binding.json',bind)
save(dest/'draft.json',source)
print('Saved and reopened',len(clips),'attack actions and original fitted mesh.',flush=True)
