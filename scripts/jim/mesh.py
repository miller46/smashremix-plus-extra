"""Articulate the two supplied meshes. Dimensions below are in OBJ or joint space."""
from mathutils import Vector, Matrix
import bpy
from source import read_obj
from scripts.blitz_humanoid.rig import runtime_world_matrices
from scripts.humanoid.export_model import collect_material


def segment(p, a, b, length, thickness, offset=0):
    axis = Vector(b)-Vector(a)
    d = Vector(p)-Vector(a)
    x = axis.normalized()
    y = Vector((0,0,-1))
    z = x.cross(y).normalized()
    y = z.cross(x)
    return (offset+d.dot(x)*length/axis.length, d.dot(y)*thickness, d.dot(z)*thickness)


def fit(i, vs):
    x,y,z = sum(map(Vector,vs),Vector())/3
    low = min(v[1] for v in vs)
    high = max(v[1] for v in vs)
    left = x > .16
    arm,leg = (4,16) if left else (10,21)
    if i in (2,4,9,10,12,14) or i in (5,6) and low>1.65:
        yaw=Matrix.Rotation(-.55,3,'Y')
        return 8, [tuple(yaw@Vector(((x-.19)*309,(y-1.71)*313+61,(z+.02)*312))+Vector((0,0,11))) for x,y,z in vs]
    if i == 5:
        return 7, [((x-.19)*355,(y-1.39)*280+4,(z+.02)*345+9) for x,y,z in vs]
    if i == 8:
        return None   # Replace the small rigid holster gun with the separate weapon.
    if i==0 or i==6 and high<.22:
        # Undo the exaggerated splay of the static source shoes.
        m = (.426,-.24) if left else (.077,-.06)
        def shoe(x,y,z):
            u=(x-m[0])*(1 if left else -1)
            w=z-m[1]
            a,b = (.54,.84) if left else (.87,.493)
            toe = (a*u+b*w)*173-21
            return (toe,20-y*274-.078*toe, (b*u-a*w)*112*(1 if left else -1))
        return leg+3,[shoe(*p) for p in vs]
    if i==6 and high<.86 and low<.78:
        hip,knee,heel = ((.216,.74,.196),(.38,.405,.145),(.418,.127,-.26)) if left else (
                         (.058,.764,.189),(-.147,.428,.25),(.076,.137,-.057))
        if low<.22:
            return leg+1,[segment(p,knee,heel,192,177) for p in vs]
        return leg,[segment(p,hip,knee,166,195) for p in vs]
    if (i==1 and -.16<x<.55) or (i==3 and high<.9):
        return 1,[((x-.15)*292,(y-1.146)*273,(z-.155)*273-14) for x,y,z in vs]
    shoulder,elbow,wrist,knuckles = ((.603,1.384,-.162),(.838,1.053,-.275),(.866,.889,-.045),(.849,.613,.145)) if left else (
                    (-.3,1.406,-.117),(-.528,1.053,-.109),(-.463,.914,.112),(-.399,.62,.283))
    if i==1:
        return arm+2,[segment(p,wrist,knuckles,72,214,-10) for p in vs]
    if i==7:
        return arm+1,[segment(p,elbow,wrist,99,248,3) for p in vs]
    if i==6 and abs(x-.164)>.436:
        return arm,[(max(-46,min(137,u)),max(-61,min(61,v)),max(-61,min(61,w)))
                    for u,v,w in (segment(p,shoulder,elbow,124,273) for p in vs)]
    return 2,[((x-.16)*309,(y-1.146)*307,(z-.055)*284-8) for x,y,z in vs]


def joints():
    # The source is a continuous posed skin. Close the inner shoulders, hips,
    # elbows, knees and glove sockets exposed when splitting it into rigid pieces.
    import math
    for j,center,a,b,c,tint in [(2,(0,35,-9),137,76,63,'e8ebf7'),(1,(0,-81,-5),62,40,49,'f3f5ff')]+[
            p for arm,leg in [(4,16),(10,21)] for p in [
            (arm,(24,0,0),74,65,65,'f5f6ff'),(arm,(88,0,0),62,50,50,'eff0f9'),(arm+1,(1,0,0),35,39,39,'ededfa'),
            (arm+1,(61,0,0),63,34,35,'292eb8'),(arm+2,(6,0,0),35,30,31,'3130be'),
            (leg,(72,0,0),104,26,28,'f3f5ff'),(leg+1,(4,0,0),38,25,25,'eeeefa'),
            (leg+1,(100,0,0),100,19,20,'edf0ff')]]:
        def point(x,y,z):
            return tuple(Vector(center)+Vector((a*x,b*y,c*z)))
        ring = [point(0,math.cos(k*math.tau/6),math.sin(k*math.tau/6)) for k in range(6)]
        for k,p in enumerate(ring):
            q=ring[k-1]
            yield j, [point(1,0,0),q,p], tint, None
            yield j, [point(-1,0,0),p,q], tint, None


def pieces():
    for i,mat,vs,uv in read_obj():
        answer=fit(i,vs)
        if answer:
            yield *answer,mat,uv
    yield from joints()
    for i,mat,vs,uv in read_obj(True):
        if i:
            # Gun is stowed muzzle downward at the right hip.
            yield 14,[((x+.11)*100-41,-(z+.25)*101+9,(y-.1)*101+4) for x,y,z in vs],mat,uv


def author(rig,profile):
    mesh=bpy.data.meshes.new('Super suit')
    obj=bpy.data.objects.new('Jim',mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent=rig
    obj.modifiers.new('Rigid sections','ARMATURE').object=rig
    groups=[obj.vertex_groups.new(name=j['name']) for j in profile['joints']]
    conv=Matrix(profile['authoring_to_runtime']).to_4x4().inverted()
    rest=[conv@m for m in runtime_world_matrices(profile)]
    faces=[]
    vertices,owners,polys,indices=[],[],[],{}
    for j,points,mat,uv in pieces():
        a,b,c=[Vector(tuple(round(v) for v in p)) for p in points]
        if not (b-a).cross(c-a).length:
            print('Degenerate source face',j,points)
            continue
        poly=[]
        for p in points:
            key=(j,*p)
            if key not in indices:
                indices[key]=len(vertices)
                owners.append(j)
                vertices.append(tuple(rest[j]@Vector(p)))
            poly.append(indices[key])
        polys.append(poly)
        faces.append((mat,uv))
    mesh.from_pydata(vertices,[],polys)
    mesh.update()
    for i,j in enumerate(owners):
        groups[j].add([i],1.,'REPLACE')
    layer=mesh.uv_layers.new(name='N64')
    palette={}
    for poly,(key,coords) in zip(mesh.polygons,faces,strict=True):
        if key not in palette:
            mat=bpy.data.materials.new(key.stem if coords else key)
            mat.use_nodes=True
            nodes=mat.node_tree.nodes
            base=nodes.get('Principled BSDF').inputs['Base Color']
            if coords:
                tex=nodes.new('ShaderNodeTexImage')
                tex.image=bpy.data.images.load(str(key))
                tex.image.pack()
                tex.interpolation='Closest'
                tex.extension='REPEAT' if key.stem in ('Shoes','Neck+Hands') else 'EXTEND'
                mat.node_tree.links.new(tex.outputs['Color'],base)
            else:
                base.default_value=tuple(v/255 for v in bytes.fromhex(key))+(1.,)
            palette[key]=len(mesh.materials)
            mesh.materials.append(mat)
        poly.material_index=palette[key]
        if coords:
            for i,st in zip(poly.loop_indices,coords):
                layer.data[i].uv=st


def collect(profile):
    obj=bpy.data.objects['Jim']
    assert obj.matrix_local==Matrix.Identity(4) and obj.parent.name=='HumanoidRig'
    mesh=obj.data
    rest=[m.inverted()@Matrix(profile['authoring_to_runtime']).to_4x4() for m in runtime_world_matrices(profile)]
    groups={g.index:next(j['index'] for j in profile['joints'] if j['name']==g.name) for g in obj.vertex_groups}
    mats=[collect_material(m) for m in mesh.materials]
    result=[]
    for face in mesh.polygons:
        vs=[mesh.vertices[i] for i in face.vertices]
        assert len(vs)==3 and all(len(v.groups)==1 and v.groups[0].weight==1. for v in vs)
        j,={groups[v.groups[0].group] for v in vs}
        row=dict(joint=j,vertices=[tuple(rest[j]@v.co) for v in vs],**mats[face.material_index])
        if 'texture' in row:
            row.update(uv=[tuple(mesh.uv_layers.active.data[i].uv) for i in face.loop_indices])
        result.append(row)
    return result
