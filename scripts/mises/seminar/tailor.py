"""Alter the supplied Mises scene in place, retaining the original rigid skin and book."""
import bpy
from mathutils import Vector as V
from scripts.mises.geometry import Geometry

def fit(rig):
    body=bpy.data.objects['MisesOriginalSuitedFigure']
    book=bpy.data.objects['MisesVisualBook']
    palette=['efb383','273954','536e8b','fff7d9','130f22','eee9d3','823c33','941f2d','fff0bd','261b23',
             'ffc345','ffe598','ae2a2f','d27854','485974','17243e','adb9c6','cf4350','ffdaae','543023','80501f','453044']
    mats=list(body.data.materials)
    for i,c in enumerate(palette):
        if i==len(mats):
            m=bpy.data.materials.new('Seminar '+c);m.use_nodes=True;mats.append(m)
        m=mats[i]; rgba=(*[n/255 for n in bytes.fromhex(c)],1.)
        m.diffuse_color=rgba
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=rgba
    for mat in mats[len(body.data.materials):]:body.data.materials.append(mat)
    geo=Geometry()
    def P(x,y,z):return V((x,-z,y))*.003
    def dot(j,x,y,z,w,h,d,m,n=7,r=3):
        geo.ellipsoid(j,P(x,y,z),(w*.003,d*.003,h*.003),m,n,r)
    def bar(j,a,b,w,m,w2=None):
        geo.limb(j,P(*a),P(*b),w*.003,(w2 or w)*.003,m,5)
    def box(j,x,y,z,w,h,d,m):
        geo.box(j,P(x,y,z),(w*.003,d*.003,h*.003),m)
    def panel(j,pts,m):
        q=[P(*p) for p in pts]
        tris=[(0,i,i+1) for i in range(1,len(q)-1)]
        if (q[1]-q[0]).cross(q[2]-q[0]).y>0:tris=[(a,c,b) for a,b,c in tris]
        geo.add(j,q,tris,m)
    def shape(j,levels,colors):
        # Octagon sections, front right round to front left.
        pts=[]; faces=[]
        for y,w,d,z in levels:
            pts.extend(P(w*x,y,z+d*k) for x,k in [(.61,1),(1,.47),(1,-.47),(.61,-1),(-.61,-1),(-1,-.47),(-1,.47),(-.61,1)])
        for a in range(0,len(pts)-8,8):
            for i,m in enumerate(colors):
                b=a+i;c=a+(i+1)%8
                geo.add(j,[pts[b],pts[c],pts[c+8],pts[b+8]],[(0,1,2),(0,2,3)],m)
        geo.add(j,pts,[(0,i+1,i) for i in range(1,7)]+[(len(pts)-8,len(pts)-8+i,len(pts)-7+i) for i in range(1,7)],1)
    for obj in (body,book):
        for v in obj.data.vertices:
            j=obj.vertex_groups[v.groups[0].group].name
            center=rig.data.bones[j].head_local
            p=(v.co-center)/.003
            x,y,z=p.x,p.z,-p.y
            if obj==book:
                x=(x-11.67)*2.08;y=(y-10)*1.91+48;z=(z-10)*1.85+13
            elif j=='head':
                x*=1.44;y=(y-35)*1.32+47;z=z*1.44+15
            elif j in ('neck','spine','pelvis'):
                x*=1.18;z*=1.22
            elif j.startswith('foot'):
                x*=1.34;z*=1.28;y*=1.16
            elif j.startswith('hand'):
                x*=1.42;z*=1.37;y*=1.31
            else:
                s=1 if j.endswith('L') else -1
                tilt=.17 if 'arm' in j else .11
                x=(x+s*y*tilt)*1.31-s*y*tilt;z*=1.39
            v.co=center+P(x,y,z)
    for p in body.data.polygons:
        j=body.vertex_groups[body.data.vertices[p.vertices[0]].groups[0].group].name
        if p.material_index==1 and p.normal.x<-.3:p.material_index=15
        elif p.material_index==1 and p.normal.y<-.72:p.material_index=14
        elif p.material_index==5 and p.normal.z<-.05:p.material_index=16
        elif p.material_index==0 and p.normal.z<-.38:p.material_index=13
        elif j=='spine' and p.material_index==4:p.material_index=12
    s='spine';h='head'
    shape(s,[(400,81,57,-10),(462,87,64,-3),(513,112,61,-6),(539,95,43,-18),(550,38,32,-19)],
          [1,15,15,1,15,15,14,1])
    shape('pelvis',[(324,92,60,-16),(385,81,58,-11),(428,80,58,-10)],[1,15,15,1,15,15,14,1])
    # Broad peaked lapels and a watch chain on the waistcoat.
    panel(s,[(-56,541,49),(56,541,49),(0,436,69)],3)
    for sign in (-1,1):
        def mirror(points):return [(sign*x,y,z) for x,y,z in points]
        panel(s,mirror([(0,428,73),(86,511,52),(64,517,55),(83,538,46),(42,545,51)]),2)
        panel(s,mirror([(1,530,62),(37,557,50),(46,537,57),(27,509,65)]),3)
        panel(s,mirror([(0,438,75),(53,488,68),(0,414,67)]),15)
        dot('pelvis',sign*45,382,46,12,6,5,10,5,2)
        # Thick white eyebrows, black pupil and highlight, furrowed lids.
        dot(h,sign*21,627,34,13,9,7,3)
        dot(h,sign*21,627,40,6,8,4,9)
        dot(h,sign*19,630,44,2,2,2,3,4,2)
        bar(h,(sign*5,635,42),(sign*40,646,28),5,9,4)
        bar(h,(sign*6,639,44),(sign*40,650,30),6,5,3)
        bar(h,(sign*3,598,44),(sign*29,593,31),6,5,4)
        bar(h,(sign*26,600,32),(sign*33,584,24),3,13,1)
        dot(h,sign*54,606,-9,12,20,12,0)
        dot(h,sign*60,606,-5,7,12,6,13,6,2)
        # Silver swept side locks. Keep a high bare forehead.
        bar(h,(sign*47,627,-3),(sign*42,648,-72),14,5,5)
        bar(h,(sign*48,640,-6),(sign*35,665,-62),12,5,4)
        bar(h,(sign*46,620,-2),(sign*52,605,-5),9,16,3)
    dot(h,0,613,43,12,12,17,0)
    dot(h,0,609,54,9,5,7,18,6,2)
    bar(h,(-14,585,33),(14,585,33),2,6)
    panel(s,[(0,447,77),(16,464,77),(9,515,70),(-9,515,70),(-16,464,77)],12)
    panel(s,[(0,447,78),(16,464,78),(9,515,71),(1,509,71)],17)
    box(s,0,523,67,13,10,8,12)
    box(s,0,486,76,16,3,3,10)
    panel(s,[(47,490,65),(51,509,63),(58,504,64),(68,514,62),(73,490,61)],3)
    for y in (433,406):dot(s,-5,y,68,6,6,4,10,6,2)
    for i in range(7):dot(s,-13-9*i,420-11*__import__('math').sin(i*.53),63-i*1.6,4,3,3,10,4,2)
    # Left grip wraps over the bottom edge. The right index stays extended.
    dot('hand.L',135,285,-1,29,16,13,0)
    dot('hand.L',160,304,8,10,19,10,18)
    bar('hand.R',(-143,289,-9),(-146,252,-10),10,0,7)
    dot('hand.R',-146,252,-10,7,7,7,18,5,2)
    dot('hand.R',-117,295,-14,11,12,11,0,6,2)
    for sign,side in [(1,'L'),(-1,'R')]:
        j='foot.'+side
        box(j,sign*70,10,7,26,7,49,4)
        box(j,sign*70,10,-29,24,9,20,4)
        box(j,sign*70,39,16,19,4,7,20)
        dot(j,sign*70,46,13,13,3,6,10,5,2)
        dot('thigh.'+side,sign*49,209,-18,29,37,30,1)
        dot('forearm.'+side,sign*120,414,-24,25,27,26,1)
        bar('forearm.'+side,(sign*134,327,-24),(sign*136,310,-24),25,3,23)
        dot('forearm.'+side,sign*157,318,-24,6,6,6,10,5,2)
    # Gilt H A monogram, corner bands and spine tooling.
    j='hand.L'
    for d in (-1,1):
        z=-11+23*d
        for x in (-61,61):box(j,137+x,357,z,2,75,2,10)
        for y in (-73,73):box(j,137,357+y,z,62,3,2,10)
        def line(x,y,u,v,w=5):bar(j,(137+d*x,357+y,z),(137+d*u,357+v,z),w,11)
        for x in (-42,-14):line(x,-23,x,24)
        line(-42,0,-14,0);line(4,-23,24,24);line(24,24,44,-23);line(11,-8,37,-8)
        line(-32,46,32,46,3);line(-32,-45,32,-45,3)
    for y in (287,305,408,426):box(j,70,y,-11,5,4,22,10)
    geo.save('Mises Seminar tailoring',rig,mats,'New suit, book tooling and expression on the original skin')
    book['source_kind']='Human Action, gilt monogram edition'
    bpy.context.scene['custom_moves']='Seminar, original comic moves'
    bpy.context.scene['source_status']='Refit of the original Mises scene'
