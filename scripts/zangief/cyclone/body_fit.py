"""Fit the supplied T-pose directly to the 26 native pivots. Coordinates in native units."""
import bpy,json
from pathlib import Path
from mathutils import Vector as V,Matrix
from scripts.zangief.create_source import SOURCE,read_obj,materials,simplify
from scripts.zangief.refine_cuts import coherent_source
from scripts.blitz_humanoid.rig import runtime_world_matrices

def split(poly,f):
    parts=[[],[]]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        x,y=f(a[0]),f(b[0])
        if x*y<0:
            c=tuple(aa.lerp(bb,x/(x-y)) for aa,bb in zip(a,b))
            for p in parts:p.append(c)
        if y>=0:parts[0].append(b)
        if y<=0:parts[1].append(b)
    return parts

def sections(poly):
    # Separate left/right only on the legs, then cut across (not along) each limb.
    upper,legs=split(poly,lambda p:p.y+.143)
    if upper:
        for s,j in [(1,4),(-1,10)]:
            arm,upper=split(upper,lambda p:s*p.x-.431)
            hand,arm=split(arm,lambda p:s*p.x-1.087)
            lower,top=split(arm,lambda p:s*p.x-.77)
            yield j,top;yield j+1,lower;yield j+2,hand
        head,trunk=split(upper,lambda p:p.y-.634-.49*max(0,abs(p.x)-.145))
        chest,waist=split(trunk,lambda p:p.y-.079)
        yield 8,head;yield 2,chest;yield 1,waist
    for s,j,leg in zip([1,-1],[16,21],split(legs,lambda p:p.x)):
        top,lower=split(leg,lambda p:p.y+.532-.62*(s*p.x-.465))
        calf,boot=split(lower,lambda p:p.y+.931-.56*(s*p.x-.718))
        yield j,top;yield j+1,calf;yield j+3,boot

def mesh(profile,rig,out):
    raw=read_obj(SOURCE)
    lock=json.loads((Path(__file__).parents[1]/'source-lock.json').read_bytes())
    assert raw['sha256']==next(v['sha256'] for k,v in lock['files'].items() if k.endswith('.obj'))
    welded,weld=coherent_source(raw)
    mats=materials()
    records=simplify(welded,mats,.143)
    rest=runtime_world_matrices(profile)
    at=[m.translation for m in rest]
    conv=Matrix(profile['authoring_to_runtime']).to_4x4().inverted()
    # T-pose faces -Z. Reverse depth and reverse the winding once.
    def src(p):return V((p[0],p[1],-p[2]))
    maps={}
    for s,a,h in [(1,4,16),(-1,10,21)]:
        for j,p,q,w in [(a,(s*.431,.461,0),(s*.770,.443,0),335),
                        (a+1,(s*.770,.443,0),(s*1.087,.423,0),336),
                        (h,(s*.178,-.143,0),(s*.465,-.532,0),341),
                        (h+1,(s*.465,-.532,0),(s*.718,-.931,0),331)]:
            d=src(q)-src(p);e=at[j+1]-at[j]
            maps[j]=src(p),d.normalized(),d.rotation_difference(e),e.length/d.length,w
        d=V((s,0,0));e=at[a+2]-at[a+1]
        maps[a+2]=src((s*1.087,.423,0)),d,d.rotation_difference(e),222,330
        d=V((s*.56,-1,0)).normalized()
        maps[h+3]=src((s*.718,-.931,0)),d,d.rotation_difference(V((0,-1,0))),296,330
    def fit(j,p):
        v=src(p)
        if j in maps:
            origin,d,r,l,w=maps[j];q=v-origin;ax=d*d.dot(q)
            return at[j]+r@(ax*l+(q-ax)*w)
        if j==8:return V((v.x*464,574+(v.y-.634)*460,v.z*438-16))
        return V((v.x*343,417+v.y*(281 if v.y>.079 else 315),v.z*332-13))
    vertices=[];groups={};uv=[];ids=[];edges={}
    def add(j,points,tex,mi):
        pp=[tuple(round(x) for x in rest[j].inverted()@p) for p in points]
        if (V(pp[1])-V(pp[0])).cross(V(pp[2])-V(pp[0])).length_squared<1:return
        for i in [0,2,1]:
            groups.setdefault(j,[]).append(len(vertices))
            vertices.append(conv@points[i]);uv.append(tex[i])
        ids.append(mi)
    for _,pts,uvs,m in records:
        for j,poly in sections(list(zip(pts,uvs))):
            if len(poly)<3:continue
            pp=[fit(j,q[0]) for q in poly]
            for i in range(1,len(poly)-1):
                idx=[0,i,i+1];add(j,[pp[k] for k in idx],[poly[k][1] for k in idx],m)
            for i,(v,st) in enumerate(poly):
                a,b=[tuple(round(x,5) for x in poly[k][0]) for k in [i-1,i]]
                edges.setdefault(tuple(sorted((a,b))),[]).append((j,pp[i-1],pp[i],poly[i-1][1],st,m))
    # Opposing cones extend each cut through its shared pivot under flexion.
    for group in edges.values():
        if len({r[0] for r in group})<2:continue
        for j,a,b,u,v,m in group:
            peer=next(row[0] for row in group if row[0]!=j)
            pivot=at[max(j,peer)] if max(j,peer)!=2 else V((0,441,-11))
            center=(a+b)*.5
            if j==1 and peer in (16,21):pivot=V((0,370,-11))
            axis=at[peer]-at[j]
            if j<3 or peer<3:axis=pivot-at[j] if j<3 else at[peer]-at[j]
            if j in (4,10,16,21) and peer<3:axis=at[j]-at[j+1]
            if j in (5,11,17,22) and peer<j:axis=at[peer]-at[j]
            if j==8:axis=V((0,-1,0))
            if j==2 and peer==1:axis=V((0,-1,0))
            if j==1 and peer==2:axis=V((0,1,0))
            dest=pivot+axis.normalized()*min(48.,(center-pivot).length*.87)
            add(j,[b,a,dest],[v,u,(v+u)*.5],m)
    mesh=bpy.data.meshes.new('Red Cyclone • fitted CadNav surfaces')
    mesh.from_pydata(vertices,[],[(i,i+1,i+2) for i in range(0,len(vertices),3)])
    mesh.update()
    obj=bpy.data.objects.new('Zangief',mesh);bpy.context.collection.objects.link(obj)
    for m in mats[:4]:mesh.materials.append(m)
    layer=mesh.uv_layers.new(name='ZangiefSourceUV')
    for poly,m in zip(mesh.polygons,ids):
        poly.material_index=m
        for k in poly.loop_indices:layer.data[k].uv=uv[k]
    for j,g in groups.items():
        obj.vertex_groups.new(name=profile['joints'][j]['name']).add(g,1,'REPLACE')
    obj.modifiers.new('Native joints','ARMATURE').object=rig
    print('New fit',len(ids),flush=True)
    return dict(source_page=lock['source_page'],source_game='unverified',source_obj_sha256=raw['sha256'],
        original_triangles=len(raw['faces']),source_triangles=len(records),fitted_triangles=len(ids),
        source_uv_v_integer_offset=1,reduction_ratio=.143,weld=weld)
