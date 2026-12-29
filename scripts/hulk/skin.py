"""Split the supplied skin on UV islands and bend rings. No replacement body."""
import math
from mathutils import Matrix, Vector
import bpy
from source import WORK, read_obj, region
from scripts.blitz_humanoid.rig import runtime_world_matrices
from scripts.humanoid.export_model import collect_material


def limb(p, start, end, length, radius):
    axis = Vector(end)-Vector(start)
    x = axis.normalized()
    z = x.cross(Vector((0,0,-1))).normalized()
    y = z.cross(x)
    d = Vector(p)-Vector(start)
    return d.dot(x)*length/axis.length, d.dot(y)*radius, d.dot(z)*radius


def fit(component, triangle, opened=False):
    x,y,z = sum(map(Vector, triangle),Vector())/3
    s = 1 if x>0 else -1
    arm,leg = (4,16) if s>0 else (10,21)
    if component==0:
        return 2,[(x*295,(y-1.705)*250,z*254-10) for x,y,z in triangle]
    if component in (259,260,369):
        if y>=1.125 or abs(x)<.088 and y>.99:
            return 1,[(x*279,max(-143,(y-1.68)*249),z*252-10) for x,y,z in triangle]
        hip,knee,ankle=(s*.18,1.15,-.04),(s*.23,.71,-.01),(s*.24,.195,-.025)
        if y>.707:
            return leg,[limb(p,hip,knee,161,266) for p in triangle]
        return leg+1,[limb(p,knee,ankle,191,253) for p in triangle]
    if component in (150,152,1156,1197):
        return leg+3,[((z+.035)*254, (.052-y)*252+19-(z+.035)*20, (x-.245*s)*263)
                      for x,y,z in triangle]
    if component in (156,158):
        shoulder,elbow,wrist=(s*.478,2.025,-.105),(s*.705,1.628,-.135),(s*.946,1.295,-.004)
        if y-.46*(abs(x)-.7)>1.63:
            return arm,[limb(p,shoulder,elbow,122,287) for p in triangle]
        return arm+1,[limb(p,elbow,wrist,106,279) for p in triangle]
    if abs(x)>.8:
        def knuckle(p):
            u,v,w=limb(p,(s*.946,1.295,-.004),(s*1.063,1.015,.025),88,306)
            if opened:
                # Extend the source fingers. Flatten the thumb and turn the
                # pads slightly inward to meet the other palm on contact.
                pad=max(0,min(1,(u-72)/24))
                return u*1.09,v,.62*w-s*25*pad
            # Fold the four fingertips toward the palm, preserving the nails' UVs.
            fold=max(0,min(1,(u-60)/55))
            return u-34*fold*fold,v*.91,w*.95-s*52*fold*fold
        return arm+2,[knuckle(p) for p in triangle]
    return 8,[(x*327,(y-2.214)*311,(z-.069)*288) for x,y,z in triangle]


def sockets():
    # Add recessed joint caps inside the original open cut rings. A dark rim
    # at the waist separates the torn fabric from the lower abdomen.
    for j,center,radii,shade in [
        (1,(0,-103,-11),(93,49,68),'363345'),(2,(0,-49,-13),(75,52,68),'44682c'),
        (7,(0,30,21),(62,42,55),'426227'),
        (2,(80,74,-18),(75,78,81),'557b2d'), (2,(-80,74,-18),(75,78,81),'557b2d'),
        (2,(0,49,-19),(117,102,84),'557b2d'),
        *[row for a,l in ((4,16),(10,21)) for row in (
            (a,(10,0,0),(67,62,62),'557b2d'),(a+1,(0,0,0),(51,49,46),'456c25'),
            (a+2,(6,0,0),(45,40,39),'577c29'),(a+2,(46,-5,0),(36,42,30),'577c29'),
            (l,(12,0,0),(62,64,52),'393746'),
            (l+1,(1,0,0),(49,47,43),'393645'),(l+1,(179,0,0),(36,32,29),'4e702a'))]]:
        def pt(x,y,z):
            return tuple(a+b*c for a,b,c in zip(center,radii,(x,y,z)))
        ring = [pt(0,math.cos(k*math.tau/8),math.sin(k*math.tau/8)) for k in range(8)]
        # Use the original upper-arm and trouser texture for exposed bends.
        tile=4 if shade.startswith(('36','39')) else 3
        def cap(tri):
            uv=[]
            for p in tri:
                u,v,w=[(q-c)/r for q,c,r in zip(p,center,radii)]
                uv.append((.44+.11*(w+.45*u),.22+.13*v) if tile==4 else
                          (.67+.21*(w+.37*u),.36+.21*v))
            return j,tri,tile,uv
        for k,p in enumerate(ring):
            yield cap([pt(1,0,0),ring[k-1],p])
            yield cap([pt(-1,0,0),p,ring[k-1]])


def surfaces():
    for i,verts,uv in read_obj():
        j,points=fit(i,verts)
        a,b,c=[Vector([round(v) for v in p]) for p in points]
        if (b-a).cross(c-a).length>0:
            yield j,points,*region(i,uv)
    yield from sockets()


def author(rig,profile):
    mesh=bpy.data.meshes.new('Avengers')
    obj=bpy.data.objects.new('Hulk',mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent=rig
    obj.modifiers.new('Rigid skin','ARMATURE').object=rig
    groups=[obj.vertex_groups.new(name=j['name']) for j in profile['joints']]
    axis=Matrix(profile['authoring_to_runtime']).to_4x4()
    rest=[axis.inverted()@m for m in runtime_world_matrices(profile)]
    vertices,indices,polys=[],{},[]
    faces=list(surfaces())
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
    layer=mesh.uv_layers.new(name='Body_D')
    palette={}
    for poly,(_,_,key,coords) in zip(mesh.polygons,faces,strict=True):
        if key not in palette:
            mat=bpy.data.materials.new('Body '+str(key))
            mat.use_nodes=True
            nodes=mat.node_tree.nodes
            base=nodes.get('Principled BSDF').inputs['Base Color']
            if coords:
                node=nodes.new('ShaderNodeTexImage')
                node.image=bpy.data.images.load(str(WORK/f'tile{key}.png'))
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


def palms(profile):
    """Register a second hand shape against the original skin's cut rings."""
    obj=bpy.data.objects['Hulk']
    mesh=obj.data
    if mesh.shape_keys and 'Thunderclap' in mesh.shape_keys.key_blocks:
        return
    obj.shape_key_add(name='Basis')
    key=obj.shape_key_add(name='Thunderclap')
    opened={}
    for i,tri,_ in read_obj():
        j,closed=fit(i,tri)
        if j in (6,12):
            for p,q in zip(closed,fit(i,tri,True)[1]):
                opened[j,tuple(round(x,2) for x in p)]=q
    axis=Matrix(profile['authoring_to_runtime']).to_4x4()
    rest=[axis.inverted()@m for m in runtime_world_matrices(profile)]
    used=set()
    for v in mesh.vertices:
        j=v.groups[0].group
        if j not in (6,12):
            continue
        p=rest[j].inverted()@v.co
        # Inverse bind rounding is below .001 unit. The two joint caps are
        # part of the hand as well and narrow with the palm.
        match=next((k for k in opened if k[0]==j and (Vector(k[1])-p).length<.011),None)
        if match:
            used.add(match)
            p=Vector(opened[match])
        else:
            p.z*=.72
        key.data[v.index].co=rest[j]@p
    assert used==set(opened),len(set(opened)-used)


def collect(profile,opened=False):
    obj=bpy.data.objects['Hulk']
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
        if opened and j not in (6,12):
            continue
        points=mesh.shape_keys.key_blocks['Thunderclap'].data if opened else mesh.vertices
        row=dict(joint=j,vertices=[tuple(rest[j]@points[v.index].co) for v in vs],**mats[face.material_index])
        if 'texture' in row:
            row.update(uv=[tuple(mesh.uv_layers.active.data[i].uv) for i in face.loop_indices])
        result.append(row)
    return result
