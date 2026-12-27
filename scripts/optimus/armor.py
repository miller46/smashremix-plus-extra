"""Rigid retarget of the supplied Devastation panels. Model X left, Y up, Z forward."""
from collections import defaultdict
import json
import bpy
import bmesh
from mathutils import Matrix,Vector as V
from scripts.base_human.body import Model,color
from scripts.blitz_humanoid.rig import runtime_world_matrices

def reduce(key,rows,limit):
    mesh=bpy.data.meshes.new(key)
    obj=bpy.data.objects.new(key,mesh)
    bpy.context.collection.objects.link(obj)
    mesh.from_pydata([p for f,c in rows for p in f],[],[(i,i+1,i+2) for i in range(0,len(rows)*3,3)])
    # Face attribute follows Blender's edge collapse even at UV seams.
    attr=mesh.attributes.new('panel','INT','FACE')
    attr.data.foreach_set('value',list(range(len(rows))))
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00035)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    mod=obj.modifiers.new('Budget','DECIMATE')
    mod.ratio=min(1,limit/len(rows))
    mod.use_collapse_triangulate=True
    obj2=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    baked=obj2.to_mesh()
    for face in baked.polygons:
        idx=baked.attributes['panel'].data[face.index].value
        yield [baked.vertices[i].co.copy() for i in face.vertices],rows[idx][1],face.normal.copy()
    obj2.to_mesh_clear()
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.meshes.remove(mesh)

def fit(key):
    side=1 if key.endswith('L') else -1
    a,h=(4,16) if side==1 else (10,21)
    if key.startswith('T') and key!='Torso':
        # Centre on the wheelbase. Drive clips keep the pelvis at y=200.
        return 1,lambda v:(v.x*106,v.y*106-200,(v.z+2.08)*106),(
            236 if key=='Tcab' else 34 if 'Wheel' in key else 24 if key=='Tstack' else 14)
    if key=='Waist':
        return 1,lambda v:(v.x*86,(v.y-5.55)*72-68,v.z*72),68
    if key in ('Spine01','Spine02','Torso','Glass'):
        return 2,lambda v:(v.x*94,(v.y-6.69)*88,v.z*83),dict(Spine01=50,Spine02=142,Torso=20,Glass=16)[key]
    if key=='Head':
        return 8,lambda v:(v.x*142,(v.y-7.94)*134,v.z*140+17),196
    if key.startswith('Smoke'):
        return 2,lambda v:(v.x*80,(v.y-6.69)*100,v.z*85-52),32
    if key.startswith(('Shoulder','Elbow')):
        arm=key.startswith('Elbow')

        return a+int(arm),lambda v:(((6.4 if arm else 7.53)-v.y)*(69 if arm else 105),
            -(v.z+.14)*89,(v.x-side*1.5)*96+side*23),66 if arm else 52
    if key.startswith('Hip'):
        return h,lambda v:((5.2-v.y)*94,-(v.z+.10)*78,(v.x-side*.53)*84+side*11),44
    if key.startswith('Knee'):
        return h+1,lambda v:((3.55-v.y)*73,-(v.z+.16)*69,(v.x-side*.64)*70),78
    if key.startswith(('Toe','Foot')):
        return h+3,lambda v:((v.z+.10)*68,19-v.y*78,(v.x-side*.6)*70),32 if 'Foot' in key else 14
    raise ValueError(key)

def tint(k,rgb,n,mid):
    r,g,b=rgb
    t='c6d9ec'
    if r>1.65*g and r>1.35*b:t='f22635'
    elif b>1.25*r and b>1.08*g:t='2451b6'
    elif r<47 and g<47 and b<47:t='192338'
    elif r>g*1.14 and g>1.6*b:t='ffb835'
    if 'Wheel' in k:t='192239' if abs(mid.x)<1.34 or max(rgb)<48 else 'adbcc7'
    if k in ('Glass','TWindowsR','TWindowsL'):t='52cfff'
    if k.startswith(('Smoke','Tstack','TGrill','TBumper')):t='c7d5e1'
    if k.startswith(('Knee','Foot','Toe','TLeg','TFoot')):t='2855c6' if abs(mid.x)<1.19 else '9cabbf'
    if k=='Head':t='2757cc' if b>r*1.26 else 'ddeafd'
    if k.startswith(('Shoulder','Elbow')):t='ed2030'
    shade=.68+.22*n.z+.29*n.y+.07*n.x
    shade=max(.46,min(1.1,round(shade*7)/7))
    return color(t,shade)

class Trim(Model):
    def __init__(self):
        self.faces=[]
    def tri(self,j,points,tint,uv=None):
        self.faces.append((j,points,tint,uv))
    def quad(self,j,p,tint):
        for idx in ((0,1,2),(0,2,3)):
            self.tri(j,[p[i] for i in idx],color(tint))
    def panel(self,j,x,y,z,w,h,c):
        self.quad(j,[(x-w,y-h,z),(x+w,y-h,z),(x+w,y+h,z),(x-w,y+h,z)],c)
    def glove(self,j,thumb):
        # Local +X is through the knuckles. Local -Y points up in the salute.
        self.box(j,27,0,0,33,31,31,'183e94')
        for i in range(4):
            self.box(j,54,-24+16*i,1,13,7,31,'3267d5')
        if thumb:
            self.box(j,26,-43,0,17,21,17,'4579e9')
            self.box(j,22,-77,0,14,16,14,'669cff')
        else:self.box(j,27,-17,side(j)*26,18,14,12,'4977d5')
    def trim(self):
        for s,j in ((-1,12),(1,6)):
            self.glove(j,False)
            leg=17 if s==1 else 22
            self.box(leg,95,0,0,88,46,42,'264ca6')
            self.box(leg,96,-48,0,76,5,33,'315cc5')
            self.box(leg,40,-53,0,12,5,35,'5988ea')
            self.box(leg,54,-3,48*s,27,29,6,'111c30')
            self.box(leg,54,-3,55*s,14,14,3,'97b0c8')
            self.box(leg+2,17,-3,0,60,20,41,'214cb2')
            self.box(leg+2,21,13,0,60,5,41,'183368')
            self.box(2,158*s,117,-65,9,47,12,'9aafc1')
            self.box(2,158*s,177,-65,7,16,9,'dfedff')
            # Crown blades and a faceted silver mask. Keep a dark eye socket.
            self.box(8,s*52,99,5,5,42,8,'2351c1')
            self.panel(8,s*15,53,68,16,10,'081936')
            self.quad(8,[(s*5,47,69),(s*26,51,69),(s*27,58,69),(s*4,56,69)],'84fbff')
            self.quad(8,[(0,3,76),(s*28,17,60),(s*30,44,64),(0,49,82)],'ecfbff' if s<0 else 'a2c2df')
            self.quad(2,[(s*6,36,79),(s*90,36,65),(s*87,85,65),(s*6,85,79)],'164677')
            self.quad(2,[(s*9,40,80),(s*86,40,67),(s*84,81,67),(s*9,81,80)],'42c9f9')
            self.tri(2,[(s*10,79,81),(s*75,79,70),(s*10,43,81)],color('86eaff'))
            # Shoulder warning lights.
            self.box(2,s*66,116,51,13,5,8,'ffc44e')
            self.box(2,s*34,116,51,9,5,8,'ffe68f')
        # White insignia on the left pauldron, traced from the supplied shoulder.
        for s in (-1,1):
            for poly in (((0,15),(24,26),(18,10),(3,5)),((5,0),(20,6),(16,-15),(5,-23)),
                         ((0,9),(4,0),(4,-24),(0,-26))):
                self.quad(4,[(2-y,-44,24+s*x) for x,y in poly],'ffefde')
        self.box(8,0,88,65,10,24,9,'659bff')
        self.box(7,0,17,12,33,26,32,'4a566b')
        self.panel(2,0,-32,79,42,35,'17253a')
        for y in range(-60,2,11):self.panel(2,0,y,80,39,3,'cbdfeb')
        self.box(1,0,-79,59,35,17,9,'ffb526')
    def truck(self):
        self.box(1,0,-39,192,137,106,105,'d8212c')
        self.box(1,0,-116,40,95,25,262,'1b3264')
        self.box(1,0,-75,-110,94,15,142,'234b96')
        self.box(1,0,-159,302,149,20,25,'c3d5e3')
        self.box(1,0,9,301,138,11,9,'dde6ec')
        self.box(1,0,115,186,136,15,106,'fd2935')
        for s in (-1,1):
            self.panel(1,s*92,-99,311,27,12,'fff4c1')
            self.box(1,s*92,132,264,11,6,8,'ffb234')
            self.box(1,s*53,132,264,11,6,8,'ffe78a')
            self.box(1,s*144,-12,184,3,12,116,'e7edf3')
            for y,z in ((-143,218),(-152,-109),(-152,-210)):
                for r,dx,c in [(48,149,'10192b'),(28,151,'b6c7d6'),(14,153,'35435b')]:
                    from math import sin,cos,tau
                    def point(i):return (s*dx,y+r*sin(i*tau/10),z+r*cos(i*tau/10))
                    for i in range(1,9):self.tri(1,(point(0),point(i),point(i+1)),color(c))
            self.panel(1,s*72,54,307,63,37,'46c8f8')
            self.box(1,143*s,56,208,3,36,77,'4cbbf2')
            self.tri(1,[(147*s,89,141),(147*s,89,270),(147*s,24,270)],color('89eaff'))
            self.box(1,146*s,57,180,2,38,4,'982035')
            self.box(1,144*s,-52,96,3,5,19,'c3d5e3')
            self.box(1,s*124,77,44,10,130,10,'bcd3e7')
        self.panel(1,0,-78,314,56,57,'15243b')
        for y in range(-126,-20,13):self.panel(1,0,y,316,54,3,'c6dbea')
    def axe(self):
        # A wrist-mounted blade. Each bevel shares both vertices with the
        # previous band, including the crown where the old rim pulled away.
        self.box(12,12,0,0,23,39,38,'18418d')
        self.box(12,37,0,0,11,36,35,'ffc029')
        self.box(12,63,0,0,23,28,26,'ef5511')
        def section(y,back,ridge,edge,z):
            return [(back,y, z),(ridge,y, z),(edge,y,0),
                    (ridge,y,-z),(back,y,-z)]
        rings=[section(*r) for r in [
            (-126,65,70,78,5),(-90,76,131,149,13),(-47,83,158,177,18),
            (0,61,169,190,21),(47,83,158,177,18),(90,76,131,149,13),
            (126,65,70,78,5)]]
        for a,b in zip(rings,rings[1:]):
            for i,c in enumerate(('ff8911','ffed74','fff398','ff9115','d6470e')):
                j=(i+1)%5
                self.quad(12,(a[i],a[j],b[j],b[i]),c)
        for ring in (rings[0],rings[-1][::-1]):
            for i in (1,2,3):
                self.tri(12,(ring[0],ring[i],ring[i+1]),color('ffcd36'))
        for z in (-1,1):
            self.quad(12,[(44,0,z*29),(89,34,z*25),(145,0,z*25),(89,-34,z*25)],'ffbc26')
            self.quad(12,[(58,0,z*30),(89,19,z*28),(124,0,z*28),(89,-19,z*28)],'fff492')

    def jet(self,length):
        # Both soles use local +Y for exhaust. Share one packed plume per phase.
        from math import cos,sin,tau
        def ring(y,r):
            return [(10+.16*y+r*cos(i*tau/6),y,r*sin(i*tau/6)) for i in range(6)]
        throat,lip,flare=ring(9,29),ring(28,36),ring(55,31)
        for i in range(6):
            j=(i+1)%6
            self.quad(19,(throat[i],throat[j],lip[j],lip[i]),'1262ec')
            self.quad(19,(lip[i],lip[j],flare[j],flare[i]),'80fbff')
            self.tri(19,(flare[i],flare[j],(11+.16*length,length,0)),color('1ebcff'))
            a,b=lip[i],lip[j]
            self.tri(19,(a,b,(16+.16*length,.66*length,(a[2]+b[2])*.38)),color('fffbdc'))
def side(j): return 1 if j==6 else -1

def parts(out):
    groups={k:Trim() for k in ('Robot','Truck','Approval','Energon','Ignition','Jets')}
    for key,rows in json.loads((out/'panels.json').read_bytes()).items():
        j,mapper,limit=fit(key)
        group=groups['Truck' if key.startswith('T') and key!='Torso' else 'Robot']
        for f,rgb,n in reduce(key,rows,limit):
            if key.startswith('Foot') and max(v.y for v in f)>.95:continue
            group.tri(j,list(map(mapper,f)),tint(key,rgb,n,sum(f,V())/3))
    groups['Robot'].trim()
    groups['Approval'].glove(12,True)
    groups['Truck'].truck()
    groups['Energon'].axe()
    groups['Ignition'].jet(104)
    groups['Jets'].jet(177)
    return groups

def author(rig,profile,out):
    conv=Matrix(profile['authoring_to_runtime']).to_4x4().inverted()
    rest=[conv@m for m in runtime_world_matrices(profile)]
    palette={}
    for name,model in parts(out).items():
        mesh=bpy.data.meshes.new(name)
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.collection.objects.link(obj)
        obj.parent=rig
        obj.hide_set(name!='Robot')
        obj.hide_render=name!='Robot'
        obj.modifiers.new('Rigid','ARMATURE').object=rig
        groups=[obj.vertex_groups.new(name=j['name']) for j in profile['joints']]
        index,faces,colors={},[],[]
        for j,points,rgba,_ in model.faces:
            p=[tuple(round(v) for v in xyz) for xyz in points]
            if (V(p[1])-V(p[0])).cross(V(p[2])-V(p[0])).length<1:continue
            faces.append([index.setdefault((j,q),len(index)) for q in p])
            colors.append(rgba)
        mesh.from_pydata([tuple(rest[j]@V(p)) for j,p in index],[],faces)
        mesh.update()
        for i,(j,p) in enumerate(index):groups[j].add([i],1,'REPLACE')
        for c in dict.fromkeys(colors):
            if c not in palette:
                mat=bpy.data.materials.new(bytes(c[:3]).hex())
                mat.diffuse_color=tuple((v/255)**2.2 for v in c)
                palette[c]=mat
            mesh.materials.append(palette[c])
        for p,c in zip(mesh.polygons,colors):p.material_index=mesh.materials.find(palette[c].name)
        print(name,len(faces),flush=True)

def triangles(profile,name):
    obj=bpy.data.objects[name]
    mesh=obj.data
    conv=Matrix(profile['authoring_to_runtime']).to_4x4()
    inv=[m.inverted()@conv for m in runtime_world_matrices(profile)]
    lookup={j['name']:j['index'] for j in profile['joints']}
    result=[]
    for poly in mesh.polygons:
        vs=[mesh.vertices[i] for i in poly.vertices]
        j,={lookup[obj.vertex_groups[v.groups[0].group].name] for v in vs}
        rgba=tuple(round(255*c**(1/2.2)) for c in mesh.materials[poly.material_index].diffuse_color)
        result.append(dict(joint=j,vertices=[tuple(inv[j]@v.co) for v in vs],color=rgba))
    return result
