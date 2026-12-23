"""Build and reopen the editable Achilles scene, then export the complete native package."""
from pathlib import Path
import sys,os,struct,math,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion import *
import scripts
# The frozen R43 tree also carries the track reducer on checkouts without it.
scripts.__path__.append(str(SOURCE.parents[1]/'scripts'))
import scene as art
import bpy
from mathutils import Matrix,Vector,Euler,Quaternion
from scripts.blitz_humanoid.rig import create_rig,runtime_world_matrices
from scripts.blitz_humanoid.profile import load_profile,read_donor
from scripts.blitz_humanoid.animation import decode_tracks,unpack_pose
from scripts.blitz_humanoid.export_animation import export_action,_curves
from scripts.blitz_humanoid.model import build_model
from scripts.ninja_gait_export import compact
from scripts.scorpion.air_layout import native_clip,ROOT_PROGRAM_SHA
from scripts.achilles import signature_data,attack_data,combat_data,recovery_data
from scripts.achilles.native_audit import sphere,shaft_spheres,display_triangles

assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
def save(p,x):
    p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n',encoding='utf8',newline='\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

profile=load_profile(SOURCE/'profile.json')
old=runtime_world_matrices(profile)
# Native long bones roll around X. Keep item_light attached to hand.R.
limb=Matrix(((0,0,1),(-1,0,0),(0,-1,0)))
foot=Matrix(((0,0,1),(0,-1,0),(1,0,0)))
basis=[Matrix.Identity(3) for j in NAMES]
for j in (3,4,5,6,9,10,11,12,15,16,17,20,21,22):basis[j]=limb
for j in (18,19,23,24):basis[j]=foot
rest=[Vector(p) for p in REST]
rest[0]=rest[1]
for i,joint in enumerate(profile['joints']):
    if i==13:continue
    k=PARENT[i]
    parent=basis[k].transposed() if i else Matrix.Identity(3)
    xyz=parent@(rest[i]-rest[k] if i else rest[i])
    joint['bind_local'].update(translation=list(xyz),rotation_radians=list((parent@basis[i]).to_euler()))
profile['authoring']['note']='A01. Translate pelvis, key rotations on anatomical bones. Body root and native sockets locked.'
bind=runtime_world_matrices(profile)
source=json.loads((SOURCE/'source-manifest.json').read_bytes())['animations']
slots={s:(n,loop) for s,(_,n,loop) in CLIPS.items()}
for s,c in source.items():slots.setdefault(s,(c['report']['duration_ticks'],c['report']['loop']))
def sample(slot,t):
    m=build(slot,t)
    w=[Matrix(r[:,:3])@b for r,b in zip(m,basis)]
    # Root is immutable. A turn must live in the pelvis against an unturned parent.
    w[0]=Matrix.Identity(3)
    return w,Vector(m[1,:,3])
def compatibility(slot,n):
    # Transport original world-space acting, including spear orientation (+Y in the prior bind).
    data=decode_tracks((SOURCE/'animations'/(slot+'.bin')).read_bytes(),26)
    grounded=slot not in ('NAIR','FAIR','BAIR','UAIR','DAIR') and not slot.endswith('_AIR')
    for t in range(n+1):
        w=[]
        for i,tr in data.items():
            vals=unpack_pose(tr.sample(t))
            local=Euler(vals[:3]).to_matrix().to_4x4()
            local.translation=Vector(vals[3:6])
            w.append(w[PARENT[i]]@local if i else local)
        r=[a.to_3x3() for a in w]
        r[0]=Matrix.Identity(3)
        for j in (6,12):
            hand=r[j]@old[j].to_3x3().transposed()
            if j==12:hand=hand@Matrix.Rotation(-pi/2,3,'X')
            r[j]=hand@basis[j]
        pos=(w[16].translation+w[21].translation)*.5
        soles_y=[]
        for j in (16,21):
            ankle=pos+r[1]@(rest[j]-rest[1])+r[j]@Vector((158,0,0))+r[j+1]@Vector((158,0,0))
            soles_y.append(ankle.y+min(soles[j]@np.array((r[j+3]@foot.transposed())[1])))
        pos.y+=max(.4,min(w[19].translation.y,w[24].translation.y)-19)-min(soles_y)
        # Connect recovery to its own loop, without touching the launch or active window.
        target=None
        if slot.startswith('USP_'):
            if t>=19:target,alpha='FALL_SPECIAL',smooth((t-19)/(n-19))
            elif t<5:target,alpha=('IDLE' if grounded else 'FALL'),smooth(1-t/5)
        elif slot=='TAUNT' or slot in attack_data.ATTACKS or slot in combat_data.COMBAT:
            left=0 if slot.startswith('LANDING_') else smooth(1-t/3)
            alpha=max(left,smooth(1-(n-t)/6))
            target='IDLE' if grounded else 'FALL'
        if target and alpha:
            a,q=sample(target,0)
            r=[x.to_quaternion().slerp(y.to_quaternion(),alpha).to_matrix() for x,y in zip(r,a)]
            pos=pos.lerp(q,alpha)
        yield r,pos

def author(rig,slot,*,spec=None,frames=None,markers=None):
    n,loop=slots[slot] if spec is None else spec
    if frames is None:
        frames=[sample(slot,t) for t in range(n+1)] if slot in CLIPS else list(compatibility(slot,n))
    if loop:frames[-1]=frames[0]
    act=bpy.data.actions.new('ACHILLES_'+slot)
    act.use_fake_user=True
    rig.animation_data.action=act
    samples={}
    for j,name in enumerate(NAMES):
        if j in profile['authoring']['immutable_joints']:continue
        bone=rig.pose.bones[name]
        bone.rotation_mode='QUATERNION'
        bone.keyframe_insert('rotation_quaternion',frame=0,group=name)
        change=Matrix(profile['authoring_to_runtime']).normalized()@bone.bone.matrix_local.to_3x3()
        k=PARENT[j]
        keys=[]
        for w,_ in frames:
            rotation=basis[k]@w[k].transposed()@w[j]@basis[j].transposed()
            q=(change.transposed()@rotation@change).to_quaternion()
            if keys:q.make_compatible(keys[-1])
            keys.append(q)
        samples[bone.path_from_id('rotation_quaternion')]=keys
        if j==1:
            bone.keyframe_insert('location',frame=0,group=name)
            samples[bone.path_from_id('location')]=[change.transposed()@(pos-bind[1].translation)/art.SCALE for _,pos in frames]
    for curve in _curves(act):
        values=[u for t,q in enumerate(samples[curve.data_path]) for u in (t,q[curve.array_index])]
        curve.keyframe_points.add(n)
        curve.keyframe_points.foreach_set('co',values)
        for key in curve.keyframe_points:key.interpolation='LINEAR'
        curve.update()
    if markers is None:markers=source.get(slot,{}).get('markers',[])
    for mark,f in markers:act.pose_markers.new(mark).frame=f
    rig.animation_data.action=None

def scene(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig=create_rig(profile)
    rig.show_in_front=False
    rig.animation_data_create()
    rig['Rage']=0.
    rig.id_properties_ui('Rage').update(min=0.,max=120.,description='Material Preview only')
    art.model,art.coords,art.SCALE=model,coords,profile['authoring_to_runtime'][0][0]
    art.build_mesh(rig)
    sc=bpy.context.scene
    sc.render.fps=60
    sc.render.fps_base=1
    for s in slots:author(rig,s)
    rig.animation_data.action=bpy.data.actions['ACHILLES_IDLE']
    sc.frame_start=0
    sc.frame_end=slots['IDLE'][0]-1
    sc.frame_set(0)
    sc.view_settings.view_transform='Standard'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.shading.color_type='VERTEX'
            space.shading.light='STUDIO'
            reg=space.region_3d
            reg.view_location=(0,0,1.16)
            reg.view_distance=3.85
            reg.view_rotation=Quaternion((0,0,1),.82)@Quaternion((1,0,0),pi/2-.05)
            reg.view_perspective='ORTHO'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)

def pack_model(ob):
    mesh=ob.data
    assert len(mesh.polygons)==len(model.faces) and len(mesh.vertices)==len(coords)
    local=[w.inverted()@Matrix(profile['authoring_to_runtime']).to_4x4() for w in bind]
    groups=[NAMES.index(g.name) for g in ob.vertex_groups]
    triangles=[]
    props={'shaft':[],'blade':[],'disc':[]}
    for poly in mesh.polygons:
        ids=list(poly.vertices)
        owners={groups[g.group] for i in ids for g in mesh.vertices[i].groups if g.weight==1}
        assert len(owners)==1
        j=next(iter(owners))
        pts=[tuple(round(x) for x in local[j]@mesh.vertices[i].co) for i in ids]
        if not (Vector(pts[0])-Vector(pts[1])).cross(Vector(pts[2])-Vector(pts[1])).length_squared:continue
        color=mesh.color_attributes['Bronze'].data[poly.loop_start].color_srgb
        triangles.append(dict(joint=j,vertices=pts,color=[round(255*c) for c in color]))
        if ids[0]>=model.point_start:props['blade'].extend(pts)
        elif ids[0]>=model.shaft_start:props['shaft'].extend(pts)
        elif ids[0]>=model.disc_start:props['disc'].extend(pts)
    _,donor,base=read_donor(ROOT/'smashremix/roms/original.z64')
    main,raw,info=build_model(profile,donor,base,triangles)
    prior=bytearray((SOURCE/'main.bin').read_bytes())
    for obj in (*profile['visuals']['model_variants'],*profile['visuals']['electric_skeleton_displays']):
        field=obj['field']
        prior[field+2:field+4]=main[field+2:field+4]
    # Both sides of open panels must display. Restore backface culling on exit.
    data=bytearray(raw)
    for j,start in info['display_offsets'].items():
        assert data[start+16:start+20]==bytes.fromhex('d9fdffff')
        data[start+16:start+20]=bytes.fromhex('d9fdf9ff')
        end=next(k for k in range(start,len(data),8) if data[k]==0xdf)
        assert data[end-8:end]==bytes.fromhex('d9ffffff00020000')
        data[end-4:end]=bytes.fromhex('00020400')
    count=sum(len(display_triangles(data,start)) for start in info['display_offsets'].values())
    assert count==len(triangles)
    scale=struct.unpack_from('>f',prior,profile['engine']['attribute_offset'])[0]
    assert abs(scale-1.05)<.001
    shaft,proof=shaft_spheres(props['shaft'])
    unscaled=[sphere(props['blade']),*shaft]
    shield=sphere(props['disc'])
    geo=dict(spear=dict(hitboxes=[dict(center=t['center'],radius=math.ceil(t['radius']*scale)) for t in unscaled],
                        continuous_shaft=proof,unscaled=unscaled),shield=shield,
             grab=dict(center=shield['center'],radius=math.ceil(shield['radius']*scale)))
    (DEST/'character.bin').write_bytes(data)
    (DEST/'main.bin').write_bytes(prior)
    print('Native model',len(data),count,shield,geo['spear']['hitboxes'],flush=True)
    return geo,dict(triangles=count,model_bytes=len(data),display_offsets=info['display_offsets'])

def export():
    path=DEST/'achilles.blend'
    if 'resume' not in sys.argv:scene(path)
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    rig=bpy.data.objects['HumanoidRig']
    geo,info=pack_model(next(ob for ob in bpy.context.scene.objects if ob.type=='MESH'))
    save(DEST/'profile.json',profile)
    clips={}
    routes={}
    lines=['// Keep native movement, turn events and jump inputs.']
    for slot,(n,loop) in slots.items():
        action=bpy.data.actions['ACHILLES_'+slot]
        raw,report=export_action(profile,rig,action,loop=loop)
        packed,error=compact(raw,13200)
        flags=1
        if slot in ROOT_PROGRAM_SHA:
            # The unmodified Captain hidden root program shared by the R43 packages.
            base=(SOURCE.parent/'Scorpion/animations'/(slot+'.bin')).read_bytes()
            span=base[104:4*struct.unpack_from('>H',base,6)[0]]
            packed=native_clip(slot,packed,span,span[:-2])
            flags=0x40000001 if slot=='RUN_TURN' else 0x80000001
        assert len(packed)<=13648 and report['duration_ticks']==n
        (DEST/'animations'/(slot+'.bin')).write_bytes(packed)
        print(slot,len(packed),error,flush=True)
        clips[slot]=dict(action=action.name,report=report,markers=[(m.name,m.frame) for m in action.pose_markers],packed_tolerance=error)
        routes[slot]=dict(action=action.name,duration_ticks=n,loop=loop,markers=clips[slot]['markers'])
        if slot in CLIPS and slot not in source:
            ids=[20,21] if slot=='JUMP_SQUAT' else [CLIPS[slot][0]]
            routes[slot].update(native_actions=ids,native_flags=flags)
            for i in ids:lines.append(f'Character.edit_action_parameters(ACHILLES,0x{i:X},File.ACHILLES_ANIM_{slot},-1,0x{flags:X})')
    for script,fn in [('moves',signature_data),('attacks',attack_data),('combat',combat_data),('recovery',recovery_data)]:
        (DEST/(script+'_data.asm')).write_bytes(fn.move_data(clips,geo))
    (DEST/'AchillesMovement.asm').write_bytes(('\n'.join(lines)+'\n').encode('ascii'))
    (DEST/'main.asm').write_bytes((SOURCE/'main.asm').read_bytes().rstrip()+b'\ninclude "./AchillesMovement.asm"\n')
    assert {p.stem for p in (DEST/'animations').glob('*.bin')}==set(slots)
    save(DEST/'animation_sources.json',dict(schema='achilles-motion-a01',bindings=routes,
        authored_source_actions={r['action']:s for s,r in routes.items()}))
    files={p.relative_to(DEST).as_posix():sha(p) for p in sorted(DEST.rglob('*')) if p.is_file() and p.name!='source-manifest.json'}
    save(DEST/'source-manifest.json',dict(schema='achilles-a01',files=files,source='achilles.blend',
        prior=sha(SOURCE/'source-manifest.json'),animations=clips,geometry=geo,**info,
        authored=list(CLIPS),retargeted=[s for s in slots if s not in CLIPS],live_gameplay_verified=False))

if __name__=='__main__':export()
