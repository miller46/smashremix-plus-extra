"""Author full-speed signature actions on the preserved classic scene, then reopen and pack."""
import bpy,sys,os,hashlib,json,math
from pathlib import Path
from mathutils import Matrix,Vector
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(ROOT),str(HERE)]
from scripts.blitz_humanoid.profile import load_profile
from scripts.blitz_humanoid.rig import runtime_world_matrices
from scripts.blitz_humanoid.export_animation import export_action,_curves
from scripts.drmundo.author_recovery import two_link
from scripts.drmundo.source_contract import retain_original_ids
from scripts.drmundo.author_signatures import snapshot
from hand import companion
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
stage=int(sys.argv[-1])
src=Path(bpy.data.filepath).parent
out=ROOT/'artifacts/drmundo/specials'
pkg=out/'workspace/extra_characters/DrMundo'
profile=load_profile(src/'profile.json')
rig=bpy.data.objects['HumanoidRig']
rest={b.name:b.head_local.copy() for b in rig.data.bones}
bones=rig.pose.bones
scene=bpy.context.scene
scene.render.fps=60
retain_original_ids()
original=snapshot(rig)
assert len(bpy.data.actions)==61
def weapon_faces():
    obj=bpy.data.objects['DrMundo_Riot_import']
    mask=obj.data.attributes['ClassicSourceWeapon']
    assert mask.domain=='FACE' and mask.data_type=='BOOLEAN'
    m=runtime_world_matrices(profile)[12].inverted()@Matrix(profile['authoring_to_runtime']).to_4x4()
    return [[tuple(round(x) for x in m@obj.data.vertices[i].co) for i in p.vertices]
            for p in obj.data.polygons if mask.data[p.index].value]

def ease(t,*knots):
    if t<=knots[0][0]:return knots[0][1]
    for (a,x),(b,y) in zip(knots,knots[1:]):
        if t<=b:
            w=(t-a)/(b-a)
            return x+(y-x)*(w*w*(3-2*w))
    return knots[-1][1]

def rot(x=0,y=0,z=0):
    return Matrix.Rotation(z,4,'Z')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(x,4,'X')

def orient(name,m,absolute=True):
    b=bones[name]
    q=b.bone.matrix_local.to_quaternion() if absolute else b.matrix.to_quaternion()
    b.matrix=Matrix.LocRotScale(b.head,m.to_quaternion()@q,(1,1,1))
    b.location=(0,0,0)
    bpy.context.view_layer.update()

def body(dip,travel,lean,twist,nod,look,bank=0):
    b=bones['pelvis']
    b.matrix=Matrix.Translation((0,-travel,-dip))@b.matrix
    bpy.context.view_layer.update()
    orient('spine',rot(lean,bank,twist))
    orient('head',rot(nod,0,look))

def arm(side,goal,pole,wrist=0,roll=0):
    two_link(rig,'upper_arm.'+side,'forearm.'+side,'hand.'+side,goal,pole)
    orient('hand.'+side,rot(wrist,0,roll))

def legs(air,front=0,back=0,splay=0):
    if not air:
        # This rig's entire shin is only 30 mm, with the boot attached at the
        # cuff. A free IK solve of a deep dip folds it back through the thigh.
        # Prescribe the knee bend and solve the pelvis height on the arc that
        # keeps both cuffs fixed. Torso and head supply the deeper compression.
        pelvis=bones['pelvis']
        offset=pelvis.head-rest['pelvis']
        bend=min(.88,max(0,-8*offset.z))
        a=rest['shin.L']-rest['thigh.L']
        b=rest['foot.L']-rest['shin.L']
        v=a+rot(bend).to_3x3()@b
        pitch=math.asin(((a+b).y-offset.y)/math.hypot(v.y,v.z))-math.atan2(v.y,-v.z)
        height=(a+b).z-(rot(pitch).to_3x3()@v).z
        pelvis.matrix=Matrix.Translation((0,0,height-offset.z))@pelvis.matrix
        bpy.context.view_layer.update()
    for side,sign in [('R',-1),('L',1)]:
        if air:
            lift=front if side=='L' else back
            orient('thigh.'+side,rot(-lift, -sign*splay,0))
            orient('shin.'+side,rot(.48*abs(lift)+splay*.8,0,0))
            orient('foot.'+side,rot(.25*abs(lift)+.4*splay,0,sign*splay))
        else:
            orient('thigh.'+side,rot(pitch))
            orient('shin.'+side,rot(pitch+bend))
            orient('foot.'+side,rot())
            assert (bones['foot.'+side].head-rest['foot.'+side]).length < .003

def path(t,side,*knots):
    return ease(t,(0,rest['hand.'+side]),*((k,Vector(v)) for k,v in knots))

def throw(t,air):
    coil=ease(t,(0,0),(9,1),(14,0))
    drive=ease(t,(9,0),(15,1),(21,.82),(36,0))
    w=ease(t,(0,0),(7,1),(24,1),(46,0))
    body(.067*coil+.047*drive,.082*drive-.052*coil,.32*drive-.16*coil,
         .37*drive-.36*coil,.13*drive-.07*coil,-.045*coil+.07*drive,.10*coil-.06*drive)
    aim=path(t,'R',(4,(-.82,.12,1.13)),(9,(-.62,.48,1.90)),(11,(-.53,.28,2.12)),
             (13,(-.45,-.51,2.02)),(14,(-.39,-.98,1.53)),(17,(-.23,-1.05,1.02)),
             (22,(-.27,-.81,.69)),(31,(-.73,-.30,.62)),(46,rest['hand.R']))
    elbow=ease(t,(0,Vector((-1,.1,-.4))),(8,Vector((-1,-.27,-.24))),
               (12,Vector((-.89,-.23,.14))),(18,Vector((-1,-.12,.00))),(46,Vector((-1,.1,-.4))))
    wrist=ease(t,(0,0),(9,-.87),(12,-.74),(14,.05),(18,.77),(30,.30),(46,0))
    arm('R',aim,elbow,wrist)
    arm('L',rest['hand.L']+Vector((.04*w,.30*drive-.16*coil,.17*drive+.08*coil)),(1,.35,-.2),-.12*drive)
    legs(air,1.46*coil+.62*drive,-1.01*drive-.39*coil,.22*w)
    return w

slots={'BONESAW_GROUND':(46,throw,{'BONESAW_RELEASE':14}), 'BONESAW_AIR':(46,throw,{'BONESAW_RELEASE':14})}
if stage>=2:
    from agony import ignite
    slots.update({s:(22,ignite,{'IGNITION':7}) for s in ['DOSAGE_GROUND','DOSAGE_AIR']})
if stage>=3:
    from pulse import rise,fall,land
    slots.update({s:(40,rise,{'HEARTBEAT':7,'IMPACT':8,'CLEAR':18}) for s in ['USP_GROUND','USP_AIR']})
    slots.update(FALL_SPECIAL=(24,fall,{}),LANDING_SPECIAL=(22,land,{'PLANT':4}))

def bake(slot,n,fn,marks):
    name='DRMUNDO_'+slot
    rig.animation_data.action=None
    bpy.data.actions.remove(bpy.data.actions[name])
    poses=[]
    for t in range(n+1):
        scene.frame_set(t)
        for b in bones:b.matrix_basis=Matrix.Identity(4)
        bpy.context.view_layer.update()
        weight=fn(t,slot.endswith('AIR')) if fn==throw else fn(globals(),t,slot.endswith('AIR'))
        poses.append({b.name:Matrix.Identity(4).lerp(b.matrix_basis,weight) for b in bones})
    # Soften changes of elbow pole at full extension without retiming the
    # wrist snap or averaging across the ends of the falling loop.
    for repeat in range(2):
        for name in ('upper_arm.L','forearm.L','upper_arm.R','forearm.R'):
            seq=[p[name] for p in poses]
            for t in range(1,n):
                if slot.startswith('BONESAW') and name.endswith('.R') and 12<=t<=16:continue
                smooth=seq[t-1].lerp(seq[t+1],.5)
                poses[t][name]=seq[t].lerp(smooth,.46)
    a=bpy.data.actions.new('DRMUNDO_'+slot);a.use_fake_user=True
    rig.animation_data.action=a
    prev={}
    for tick,pose in enumerate(poses):
        scene.frame_set(tick)
        for j in profile['joints']:
            if j['index'] in profile['authoring']['immutable_joints']:continue
            b=bones[j['name']];b.rotation_mode='XYZ'
            m=pose[b.name]
            e=m.to_euler('XYZ',prev[b.name]) if b.name in prev else m.to_euler('XYZ')
            b.rotation_euler=e
            prev[b.name]=e.copy()
            b.keyframe_insert('rotation_euler',frame=tick,group=b.name)
            if j['index'] in profile['authoring']['translation_joints']:
                b.location=m.translation
                b.keyframe_insert('location',frame=tick,group=b.name)
    for k,v in marks.items():a.pose_markers.new(k).frame=v
    for f in _curves(a):
        for key in f.keyframe_points:key.interpolation='LINEAR'
    data,_=export_action(profile,rig,a,loop=slot=='FALL_SPECIAL')
    print(slot,len(data),flush=True)
    return data

base_mask=weapon_faces()
model,hand=companion((src/'character.bin').read_bytes(),profile,base_mask)
print(hand,flush=True)
clips={s:bake(s,*v) for s,v in slots.items()}
rig.animation_data.action=None
for b in bones:b.matrix_basis=Matrix.Identity(4)
scene.frame_set(0)
bpy.context.preferences.filepaths.save_version=0
tmp=out/'candidate.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(tmp))
bpy.ops.wm.open_mainfile(filepath=str(tmp),load_ui=False)
rig=bpy.data.objects['HumanoidRig']
assert len(bpy.data.actions)==61 and snapshot(rig)==original and weapon_faces()==base_mask
for s,data in clips.items():
    saved,_=export_action(profile,rig,bpy.data.actions['DRMUNDO_'+s],loop=s=='FALL_SPECIAL')
    assert saved==data and len(data)<51480
    (pkg/'animations'/(s+'.bin')).write_bytes(data)
(pkg/'character.bin').write_bytes(model)
(pkg/'drmundo.blend').write_bytes(tmp.read_bytes())
(pkg/'cleaver_hand.asm').write_text('// Generated from the ClassicSourceWeapon mask in drmundo.blend.\n'
    'scope MundoGrip {\n    constant ARMED(%d)\n    constant EMPTY(%d)\n}\n'%(hand['armed'],hand['empty']),newline='\n')
(out/'author.json').write_text(json.dumps(dict(stage=stage,hand=hand,slots={s:dict(duration=n,markers=m) for s,(n,fn,m) in slots.items()},blade=base_mask)))
