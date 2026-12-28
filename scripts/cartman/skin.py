"""Split the supplied skin on UV islands and bend rings. No replacement body."""
import math
from mathutils import Matrix, Vector
import bpy
from source import WORK, faces, UNIT
from scripts.blitz_humanoid.rig import runtime_world_matrices
from scripts.humanoid.export_model import collect_material


def author(rig,profile):
    mesh=bpy.data.meshes.new('South Park 64')
    obj=bpy.data.objects.new('Cartman',mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent=rig
    obj.modifiers.new('Rigid skin','ARMATURE').object=rig
    groups=[obj.vertex_groups.new(name=j['name']) for j in profile['joints']]
    axis=Matrix(profile['authoring_to_runtime']).to_4x4()
    rest=[axis.inverted()@m for m in runtime_world_matrices(profile)]
    vertices,indices,polys=[],{},[]
    inv=[m.to_3x3().inverted() for m in runtime_world_matrices(profile)]
    faces=[(j,[tuple(inv[j]@Vector(p)) for p in ps],k,uv) for j,ps,k,uv in surfaces()]
    for j,points,tex,uv in faces:
        poly=[]
        for xyz in points:
            key=(j,*xyz)
            if key not in indices:
                indices[key]=len(vertices)
                vertices.append(tuple(rest[j]@Vector(xyz)))
            poly.append(indices[key])
        polys.append(poly)
    mesh.from_pydata(vertices,[],polys)
    mesh.update()
    for (j,*_),i in indices.items():
        groups[j].add([i],1.,'REPLACE')
    layer=mesh.uv_layers.new(name='Cartman')
    palette={}
    from expressions import EXTRA_TILES
    for key in ('body_blue','body_green','body_yellow',*EXTRA_TILES):
        image=bpy.data.images.load(str(WORK/f'{key}.png'))
        image.pack()
        image.use_fake_user=True
    for poly,(_,_,key,coords) in zip(mesh.polygons,faces,strict=True):
        if key not in palette:
            mat=bpy.data.materials.new('Body '+str(key))
            mat.use_nodes=True
            nodes=mat.node_tree.nodes
            base=nodes.get('Principled BSDF').inputs['Base Color']
            if coords:
                node=nodes.new('ShaderNodeTexImage')
                node.image=bpy.data.images.load(str(WORK/f'{key}.png'))
                node.image.pack()
                node.interpolation='Closest'
                node.extension='EXTEND'
                mat.node_tree.links.new(node.outputs['Color'],base)
            else:
                base.default_value=tuple(v/255 for v in bytes.fromhex(key))+(1.,)
            palette[key]=len(mesh.materials)
            mesh.materials.append(mat)
        poly.material_index=palette[key]
        if coords:
            for i,st in zip(poly.loop_indices,coords):
                layer.data[i].uv=st


def collect(profile):
    obj=bpy.data.objects['Cartman']
    assert obj.parent.name=='HumanoidRig' and obj.matrix_local==Matrix.Identity(4)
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
# Each island keeps its OBJ axes. Inherited reactions use the donor bone axes,
# so convert from our world-aligned coordinates to native bone-local at bind.
PIVOTS={2:(0,16,0),8:(0,30,0),6:(29,26,0),12:(-29,26,0),
        19:(9,4,0),24:(-9,4,0)}


def surfaces():
    from collections import Counter
    borders={j:Counter() for j in (6,12)}
    for j,pts,key,uv in faces():
        if j in borders:
            for a,b in zip(pts,pts[1:]+pts[:1]):
                borders[j][tuple(sorted((a,b)))]+=1
        if j==8 and min(p[1] for p in pts)>43 and all(abs(v-.9375)<.001 for u,v in uv):
            uv=[(u,.97) for u,v in uv]
        yield j,[tuple((q-c)*UNIT for q,c in zip(p,PIVOTS[j])) for p in pts],key,uv
    # Seal the two shoulder seams with the coat's own red swatch.
    for j,edges in borders.items():
        for (a,b),n in edges.items():
            if n!=1 or abs(a[0])>25: continue
            sign=1 if j==6 else -1
            for part,c in [(2,(sign*19,26,0)),(j,(sign*14,26,0))]:
                yield part,[tuple((v-q)*UNIT for v,q in zip(p,PIVOTS[part])) for p in (a,b,c)],'body',[(.66,.52)]*3
    yield from props()


def cylinder(j,lo,hi,r,shade,count=10):
    def point(i,y):
        a=i*math.tau/count
        return (math.cos(a)*r,y,math.sin(a)*r)
    for i in range(count):
        a,b,c,d=point(i,lo),point(i+1,lo),point(i+1,hi),point(i,hi)
        if shade=='tin':
            # Front of the label faces the match camera at -X.
            u=1-((i+count//4)%(count//2))/(count//2)
            v=u-2/count
            yield j,[a,d,c],shade,[(u,0),(u,1),(v,1)]
            yield j,[a,c,b],shade,[(u,0),(v,1),(v,0)]
        else:
            for tri in ([a,d,c],[a,c,b],[a,b,(0,lo,0)],[d,(0,hi,0),c]):
                yield j,tri,shade,None


def props():
    yield from cylinder(10,-97,97,87,'tin',12)
    for y in (-102,96):
        yield from cylinder(10,y,y+9,92,'e3edff',12)
    yield from cylinder(10,105,108,77,'fff2cf',12)
    yield from cylinder(4,-79,293,25,'202336',8)
    for y in (-79,48,283):
        yield from cylinder(4,y,y+15,32,'676e82',8)
    for i,(cx,cy,cz,r) in enumerate([(0,0,0,95),(-32,-105,-38,76),(49,-156,45,68),(9,-225,-48,51)]):
        def dot(a,y,s):
            return (cx+r*s*math.cos(a*math.tau/7),cy+y*r,cz+r*s*math.sin(a*math.tau/7))
        for side in (-1,1):
            for k in range(7):
                a,b=dot(k,0,1),dot(k+1,0,1)
                c,d=dot(k,.70*side,.76),dot(k+1,.70*side,.76)
                for tri in ([a,b,d],[a,d,c],[c,d,dot(0,side,0)]):
                    yield 5,tri,'bbdc55' if side==1 else '6dad54',None
