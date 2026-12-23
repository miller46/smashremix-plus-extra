"""Editable Blender 5.2 study. Validate bone transforms after saving and reopening."""
import sys, os
from pathlib import Path
import bpy
from mathutils import Matrix,Vector,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent))
from body import *

assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
BASIS=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
SCALE=333.
def point(p): return BASIS@Vector(p)/SCALE
def linear(c):
    rgb=np.array(list(bytes.fromhex(c)))/255
    return (*np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4),1.)

def armature():
    bpy.ops.object.armature_add(enter_editmode=True)
    rig=bpy.context.object
    rig.name='Achilles'
    rig.data.name='Achilles | 26 joints'
    bones=rig.data.edit_bones
    bones.remove(bones[0])
    links={1:2,2:7,4:5,5:6,7:8,10:11,11:12,16:17,17:18,21:22,22:23}
    end={6:Z*30,12:Z*30,19:Z*62,24:Z*62,8:Y*70,14:Z*16}
    for i,key in enumerate(NAMES):
        bone=bones.new(key)
        bone.head=point(REST[i])
        bone.tail=point(REST[links[i]] if i in links else REST[i]+end.get(i,Y*13))
        if i: bone.parent=bones[NAMES[PARENT[i]]]
        bone.use_deform=i in set(coords[:,0])
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.data.display_type='STICK'
    rig['Rage']=0.
    rig.id_properties_ui('Rage').update(min=0.,max=120.,description='Preview colour at current damage in Material Preview')
    return rig

def material(rig):
    mat=bpy.data.materials.new('Bronze, linen and horsehair')
    if not mat.node_tree: mat.use_nodes=True
    nodes=mat.node_tree.nodes
    nodes.clear()
    connect=mat.node_tree.links.new
    mix=nodes.new('ShaderNodeMixRGB')
    mix.location=(-140,0)
    driver=mix.inputs[0].driver_add('default_value').driver
    var=driver.variables.new()
    var.name='damage'
    var.targets[0].id=rig
    var.targets[0].data_path='["Rage"]'
    driver.expression='damage/120'
    for k,name in enumerate(['Bronze','Wrath']):
        shade=nodes.new('ShaderNodeVertexColor')
        shade.layer_name=name
        shade.location=(-435,140-220*k)
        connect(shade.outputs['Color'],mix.inputs[k+1])
    surface=nodes.new('ShaderNodeBsdfPrincipled')
    surface.location=(110,0)
    surface.inputs['Roughness'].default_value=.62
    connect(mix.outputs[0],surface.inputs['Base Color'])
    output=nodes.new('ShaderNodeOutputMaterial')
    output.location=(425,0)
    connect(surface.outputs[0],output.inputs[0])
    return mat

def build_mesh(rig):
    data=bpy.data.meshes.new('Achilles | full detail')
    data.from_pydata([point(REST[int(j)]+p) for j,*p in coords],[],
                     [face[:3] for face in model.faces])
    data.update()
    assert not data.validate(verbose=True)
    data.materials.append(material(rig))
    for k,name in enumerate(['Bronze','Wrath']):
        col=data.color_attributes.new(name=name,type='FLOAT_COLOR',domain='CORNER')
        colors={key:linear(swatch(key)[k]) for key in P}
        for poly,(*_,key) in zip(data.polygons,model.faces):
            for idx in poly.loop_indices: col.data[idx].color=colors[key]
    data.color_attributes.active_color=data.color_attributes['Bronze']
    body=bpy.data.objects.new('Achilles | armour and weapons',data)
    bpy.context.collection.objects.link(body)
    body.parent=rig
    for j,key in enumerate(NAMES):
        indices=np.where(coords[:,0]==j)[0].tolist()
        if indices: body.vertex_groups.new(name=key).add(indices,1.,'REPLACE')
    mod=body.modifiers.new('Rigid attachment','ARMATURE')
    mod.object=rig
    return body

clips=['Challenge','Guard','Pursuit','Fitting','Bind']
def poses(scene,rig):
    rig.animation_data_create()
    act=bpy.data.actions.new('Study | five poses')
    rig.animation_data.action=act
    for f,slot in enumerate(clips,1):
        scene.timeline_markers.new(slot,frame=f)
        m=pose(slot)
        for j,key in enumerate(NAMES):
            bone=rig.pose.bones[key]
            bind=bone.bone.matrix_local.to_3x3()
            r=m[j,:,:3]
            if j: r=m[PARENT[j],:,:3].T@r
            else:
                bone.location=bind.transposed()@point(m[0,:,3]-REST[0])
                bone.keyframe_insert(data_path='location',frame=f,group=key)
            local=bind.transposed()@BASIS@Matrix(r)@BASIS.transposed()@bind
            bone.rotation_mode='QUATERNION'
            bone.rotation_quaternion=local.to_quaternion()
            bone.keyframe_insert(data_path='rotation_quaternion',frame=f,group=key)
    for curve in act.layers[0].strips[0].channelbags[0].fcurves:
        for key in curve.keyframe_points: key.interpolation='CONSTANT'
    scene.frame_start=1
    scene.frame_end=len(clips)
    scene.frame_set(1)

def verify(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    scene=bpy.context.scene
    body=next(ob for ob in scene.objects if ob.type=='MESH')
    assert len(body.parent.data.bones)==26 and len(body.data.polygons)==len(model.faces)
    assert len(body.data.color_attributes)==2
    report={'vertices':len(coords),'triangles':len(model.faces),'pose_error':{}}
    idx=coords[:,0].astype(int)
    for f,slot in enumerate(clips,1):
        scene.frame_set(f)
        actual=np.empty((len(coords),3),dtype=np.float32)
        obj=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        obj.data.vertices.foreach_get('co',actual.ravel())
        actual=actual*SCALE@np.array(BASIS)
        mat=pose(slot)[idx]
        expected=(mat[:,:,:3]@coords[:,1:,None])[:,:,0]+mat[:,:,3]
        error=float(np.max(np.abs(expected-actual)))
        assert error<.01,(slot,error)
        report['pose_error'][slot]=error
    print(report)
    (OUT/'scene-check.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model=Model()
    coords=np.array(model.vert)
    rig=armature()
    ob=build_mesh(rig)
    scene=bpy.context.scene
    poses(scene,rig)
    scene['Read me']='Static studies on frames 1 to 5. Change Rage on the armature in Material Preview. Original geometry and poses, native joint names. Offline only.'
    scene.view_settings.view_transform='Standard'
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.color_type='VERTEX'
    scene.display.shading.light='STUDIO'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.shading.type='SOLID'
            space.shading.color_type='VERTEX'
            space.shading.light='STUDIO'
            reg=space.region_3d
            reg.view_location=(0,0,1.23)
            reg.view_distance=3.8
            reg.view_rotation=Quaternion((0,0,1),-.39)@Quaternion((1,0,0),pi/2-.05)
            reg.view_perspective='ORTHO'
    bpy.context.preferences.filepaths.save_version=0
    OUT.mkdir(parents=True,exist_ok=True)
    path=OUT/'Achilles.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    verify(path)
