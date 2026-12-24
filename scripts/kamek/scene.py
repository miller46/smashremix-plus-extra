"""Background Blender scene authoring and reopened Action -> FigaTree export."""
import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from acting import *
from mathutils import Matrix,Vector,Euler
from scripts.blitz_humanoid.rig import create_rig, runtime_world_matrices
from scripts.blitz_humanoid.animation import pack_pose,encode_track,serialize_tracks,decode_track
from scripts.blitz_humanoid.export_animation import _curves
lease()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=60
scene.render.fps_base=1
scene.frame_start=0
scene.frame_end=144
rig=create_rig(profile)
C=Matrix(profile['authoring_to_runtime']).to_4x4()
Ci=C.inverted()
bind=runtime_world_matrices(profile)
names=[j['name'] for j in profile['joints']]
rest=[rig.data.bones[n].matrix_local.copy() for n in names]
geo=list(mesh())
vertices=[Ci@Vector(v) for j,pts,st,m,l in geo for v in pts]
data=bpy.data.meshes.new('DS robe, wand and lenses')
data.from_pydata(vertices,[],[tuple(range(i,i+3)) for i in range(0,len(vertices),3)])
data.update()
ob=bpy.data.objects.new('Kamek',data);scene.collection.objects.link(ob)
for k in ('body','glass'):
    mat=bpy.data.materials.new(k);mat.use_nodes=True
    nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(SRC/f'kamek_{k}.png'));tex.image.pack()
    tex.image.filepath='//kamek_'+k+'.png'
    tex.interpolation='Closest';tex.location=(-590,300)
    mat.node_tree.links.new(tex.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
    data.materials.append(mat)
uv=data.uv_layers.new()
shade=data.color_attributes.new(name='Light',type='BYTE_COLOR',domain='CORNER')
groups=[ob.vertex_groups.new(name=n) for n in names]
for i,(j,pts,st,m,l) in enumerate(geo):
    poly=data.polygons[i];poly.material_index=m
    groups[j].add(list(poly.vertices),1.,'REPLACE')
    for k,(x,y) in zip(poly.loop_indices,st):
        uv.data[k].uv=(x,1-y)
        shade.data[k].color_srgb=(*([l/255]*3),1)
ob.modifiers.new('Rigid joints','ARMATURE').object=rig
for k in ('kamek.obj','kamek.mtl'):bpy.data.texts.new(k).write((SRC/k).read_text())
rig.animation_data_create()
for bone in rig.pose.bones:bone.lock_location=(False,)*3
mixed={'RUN_TURN','DASH_ATTACK','JUMP_B','AIR_JUMP_B','ENTRANCE_ARRIVE','ENTRANCE_SETTLE'}
def tracks(path):
    raw=path.read_bytes()
    a=[(v&65535)*4 for v in struct.unpack_from('>26I',raw)]+[len(raw)]
    return [raw[i:j] for i,j in zip(a,a[1:])]
mapping={}
for path in sorted((ABI/'animations').glob('*.bin')):
    slot=path.stem
    if slot.startswith('NATIVE_'):continue
    ref=decode_track(tracks(path)[1])
    name=slot.replace('BONESAW','GLYPH').replace('DOSAGE','HEX')
    mapping[name]=(ref.duration,ref.loop,slot)
mapping['HOLD']=(60,True,'HOLD')
basis=[bind[i].inverted()@C@rest[i] for i in range(26)]
inv=[m.inverted() for m in basis]
# Basis matrices carry the source-to-runtime unit conversion.
def authored(slot,t,n):
    w=[Matrix(x).to_4x4() for x in pose(slot,t,n)]
    return [Ci@w[i]@basis[i] for i in range(26)]
for slot,(n,loop,old) in mapping.items():
    act=bpy.data.actions.new('KAMEK_'+slot);act.use_fake_user=True
    rig.animation_data.action=act
    prev={}
    for t in range(n+1):
        pose_world=authored(slot,0 if loop and t==n else t,n)
        for j,name in enumerate(names):
            if j in (0,13,25):continue
            k=parent[j]
            value=rest[j].inverted()@rest[k]@pose_world[k].inverted()@pose_world[j]
            b=rig.pose.bones[name]
            b.rotation_euler=value.to_euler('XYZ',prev.get(j,Euler()))
            prev[j]=b.rotation_euler.copy()
            b.location=value.translation
            if j in (1,2,4,6,7,8,10,12,18,19,23,24) or b.location.length>1e-4:
                b.keyframe_insert('rotation_euler',frame=t,group=name)
                b.keyframe_insert('location',frame=t,group=name)
    for curve in _curves(act):
        for key in curve.keyframe_points:key.interpolation='LINEAR'
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
rig.animation_data.action=bpy.data.actions['KAMEK_IDLE']
rig.show_in_front=False
scene.frame_set(0)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(PKG/'kamek.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(PKG/'kamek.blend'),load_ui=False)
rig=bpy.data.objects['HumanoidRig'];scene=bpy.context.scene
ob=bpy.data.objects['Kamek']
assert len(ob.data.polygons)==len(geo)
for i,(j,pts,st,m,l) in enumerate(geo):
    poly=ob.data.polygons[i]
    assert poly.material_index==m
    for vi,li,point,coord in zip(poly.vertices,poly.loop_indices,pts,st):
        vtx=ob.data.vertices[vi];assert ob.vertex_groups[vtx.groups[0].group].name==names[j]
        assert (C@vtx.co-Vector(point)).length<.001
        u,v=ob.data.uv_layers.active.data[li].uv
        assert np.max(np.abs(coord-[u,1-v]))<1e-5
print('Reopened fitted mesh and',len(mapping),'actions',flush=True)
bindings={}
for slot,(n,loop,old) in mapping.items():
    act=bpy.data.actions['KAMEK_'+slot];rig.animation_data.action=act
    prev={};samples=[[] for _ in names]
    for t in range(n+1):
        scene.frame_set(t)
        w=[C@rig.pose.bones[name].matrix@inv[j] for j,name in enumerate(names)]
        for j,name in enumerate(names):
            m=w[parent[j]].inverted()@w[j] if j else w[j]
            rot=m.to_euler('XYZ',prev.get(j,Euler()))
            prev[j]=rot.copy()
            samples[j].append(pack_pose((*rot,*m.translation,1,1,1)))
    for seq in samples:
        if loop:seq[-1]=seq[0]
    if slot=='HOLD':
        write(OUT/'hold.json',[[r/512 for j in (8,10,11,12) for r in samples[j][t][:3]] for t in range(61)])
        continue
    streams=[encode_track(seq,loop=loop) for seq in samples]
    if old in mixed:streams=[tracks(ABI/'animations'/f'{old}.bin')[0]]+streams[:25]
    raw=serialize_tracks(dict(enumerate(streams)),26)
    dest=PKG/'animations'/f'{slot}.bin';dest.write_bytes(raw)
    assert len(raw)<51480,(slot,len(raw))
    bindings[slot]=dict(action=act.name,loop=loop,duration=n,hidden_prefix=old in mixed,sha256=sha(dest))
write(PKG/'animation_sources.json',dict(scene='kamek.blend',rig=rig.name,bindings=bindings,hold='KAMEK_HOLD'))
print('Saved actions',len(bindings),flush=True)
