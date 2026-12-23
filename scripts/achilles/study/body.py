"""Original solid-colour geometry. Each vertex belongs to one native joint."""
from pose import *

# Study palette. Hot swatches display the upper end of the proposed rage curve.
P={
 'skin':('ef975e','f26d43'),'warm':('c66239','bc392b'),'light':('ffbe7c','ff9062'),
 'umber':'813520','ink':'22182b','ebony':'151329','teeth':'ffefc6','eye':'fff5db',
 'iris':'397386','leather':'713327','strap':'3c2023','ash':'562d29',
 'bronze':('d07b2e','de4022'),'dark':('864020','931e21'),'gold':('ffbc46','ff882d'),
 'rim':('ffdd85','ffc34b'),'pale':'fff1c9','sun':'ffc44b','sunglow':'ffe08b',
 'navy':'192349','marine':'263568','shadow':'101733','white':'f2e6cd',
 'blond':'ffbd46','curl':'cb6726','plume':('ffe196','e32126'),
 'flame':('fff3c2','ff5940'),'crest':('e6a438','ac1229'),'root':('b96822','72152a'),
 'metal':'a3bdd0','silver':'edfaff','steel':'60718a'
}
def swatch(k):
    c=P[k]
    return (c,c) if isinstance(c,str) else c

class Model:
    def __init__(self):
        self.vert,self.faces=[],[]
        self.j=0
        self.torso()
        for s,a,h in LIMBS:
            self.leg(s,h)
            self.arm(s,a)
        start=len(self.vert)
        self.head()
        self.helmet()
        for i in range(start,len(self.vert)):
            j,x,y,z=self.vert[i]
            self.vert[i]=(j,x*1.12,y*1.075+3,z*1.09)
        self.shield()
        self.spear()
    def point(self,p):
        self.vert.append((self.j,*(p-REST[self.j])))
        return len(self.vert)-1
    def tri(self,c,i,j,k):
        if c: self.faces.append((i,j,k,c))
    def panel(self,c,pts):
        ids=[self.point(v(*p)) for p in pts]
        for a,b in zip(ids[1:],ids[2:]): self.tri(c,ids[0],a,b)
    def link(self,lo,hi,c):
        n=len(lo)
        for i in range(n):
            j=(i+1)%n
            color=c if isinstance(c,str) else c[i%n]
            self.tri(color,lo[i],lo[j],hi[j])
            self.tri(color,lo[i],hi[j],hi[i])
    def shell(self,rows,colors,n=10,center=(0,0,0),rot=I,phase=0,caps=True):
        # Rows are altitude, lateral and sagittal radii, then optional z/x offsets.
        if isinstance(colors,str): colors=[colors]*(len(rows)-1)
        rings=[]
        for y,w,d,*off in rows:
            z,x=(off+[0,0])[:2]
            ring=[]
            for k in range(n):
                t=(k+phase)*2*pi/n
                p=v(x+sin(t)*w,y,z+cos(t)*d)
                ring.append(self.point(center+rot@p))
            rings.append(ring)
        for k,c in enumerate(colors): self.link(rings[k],rings[k+1],c)
        if caps:
            for end,(ids,c) in enumerate([(rings[0][::-1],colors[0]),(rings[-1],colors[-1])]):
                if isinstance(caps,tuple) and not caps[end]: continue
                for i in range(2,n): self.tri(c if isinstance(c,str) else c[0],ids[0],ids[i-1],ids[i])
        return rings
    def ball(self,center,r,c,n=7,rot=I):
        w,h,d=r
        self.shell([(-h,w*.38,d*.38),(0,w,d),(h,w*.42,d*.42)],c,min(n,5),center,rot)
    def blade(self,edges,colors):
        # Ribbon with two raised spines, useful for flowing sections and ornaments.
        rings=[]
        for a,b,w in edges:
            a,b=v(*a),v(*b)
            rings.append([self.point(p) for p in (a,(a+b)*.5+w,b,(a+b)*.5-w)])
        for i in range(1,len(rings)): self.link(rings[i-1],rings[i],colors)

    def torso(self):
        self.j=1
        self.shell([(318,72,48),(349,83,58),(388,56,42),(411,55,43)],
                   ['shadow','navy','strap'],10,caps=(True,False))
        self.shell([(354,78,55),(361,78,56),(383,70,53),(389,68,50)],['gold','leather','gold'],10,caps=False)
        self.ball((0,371,57),(24,17,7),'gold',8)
        self.ball((0,371,64),(14,11,3),'dark',6)
        self.ball((0,371,67),(8,7,3),'rim',6)
        # Short, hinged-looking tassets anchor the split skirt to the belt.
        for s in (-1,1):
            for t in (.20,.59,.98,1.37,1.76,2.15,2.54,2.93):
                def tab(a,y,r):
                    return (s*82*r*sin(a),y,58*r*cos(a))
                t1=tab(t-.18,359,.96)
                t2=tab(t+.18,359,.96)
                t3=tab(t+.15,333,1.14)
                t4=tab(t-.15,333,1.14)
                end=tab(t,326,1.16)
                self.panel('leather',[t1,t2,t3,t4])
                self.panel('gold',[t3,end,t4])
        self.j=2
        # Bronze cuirass with a rolled hem, narrowed waist and high collar.
        self.shell([(379,60,46),(391,67,51),(398,68,52),(404,60,47),
                    (435,69,53),(476,92,60),(503,101,55),(522,86,45),(540,41,34)],
                   ['dark','gold','dark','bronze','bronze','bronze','gold','bronze'],12)
        for s in [-1,1]:
            self.shell([(451,36,8,44,s*37),(466,42,16,44,s*40),
                        (495,43,15,44,s*41),(516,31,9,36,s*38)],
                       ['dark','bronze','gold'],7,caps=(True,False))
            self.panel('gold',[(s*6,456,59),(s*63,463,57),(s*42,450,57),(s*8,446,57)])
            self.panel('gold',[(s*5,438,55),(s*50,445,43),(s*28,431,55),(s*4,428,55)])
            self.panel('dark',[(s*5,425,55),(s*42,430,49),(s*29,419,51)])
            self.panel('gold',[(s*3,417,52),(s*27,416,48),(s*2,403,50)])
            self.ball((s*70,515,29),(13,13,8),'dark',7)
            self.ball((s*70,516,35),(10,10,7),'rim',7)
        self.shell([(524,49,40),(533,48,42),(538,43,38),(541,39,34)],
                   ['navy','gold','rim'],12,caps=False)
        self.j=7
        self.shell([(515,32,31),(543,30,29),(576,35,34)],['warm','skin'],8,caps=False)
    def leg(self,s,h):
        self.j=h
        x=s*37
        self.shell([(-170,27,26,6),(-150,31,34,5),(-116,34,37,2),
                    (-67,42,47,3),(-27,42,48,-2),(13,35,39,-3)],
                   ['skin','skin','skin','skin','warm'],8,(x,HIP,0),caps=False)
        # Individual panels of the tunic follow their own thigh.
        cols=['white','navy','marine','navy','navy','navy','navy','navy','navy','navy']
        if s<0: cols=cols[::-1]
        skirt=self.shell([(-72,52,62,1,s*3),(-67,53,63,1,s*3),(-15,48,57),(13,31,37)],
                         ['gold',cols,'navy'],10,(x,HIP,0),caps=(True,False))
        for ring in skirt[:2]:
            for i,idx in enumerate(ring):
                j,px,py,pz=self.vert[idx]
                self.vert[idx]=(j,px,py+13*sin(i*pi/5)**2,pz)
        self.j=h+1
        self.shell([(-173,18,16),(-148,23,24),(-140,23,26),(-126,23,25),(-75,30,34,-3),
                    (-47,33,37,-3),(-34,33,36,-2),(-27,34,37,-2),(-20,30,31),(10,26,28)],
                   ['warm','gold','dark','bronze','bronze','dark','rim','dark','skin'],
                   8,(x,KNEE,0),caps=(False,True))
        # Raised central rib and knee plate, sunk into the shin along both edges.
        self.blade([((x,48,20),(x,48,26),X*2),
                    ((x,112,23),(x,112,34),X*8),
                    ((x,152,22),(x,152,38),X*13)],['bronze','gold','rim','dark'])
        self.shell([(-28,16,15,14),(-7,30,24,18),(15,27,22,15),(24,16,14,9)],
                   ['dark','bronze','gold'],7,(x,KNEE,0))
        self.j=h+3
        self.shell([(0,27,50,22),(8,28,51,22),(16,27,50,22),(24,26,47,20),
                    (38,22,27,1),(50,18,18,0)],
                   ['strap','leather','skin','skin','warm'],9,(x,0,0))
        for z,y,w in [(44,26,29),(20,34,27)]:
            self.shell([(-11,w,11),(7,w,10),(10,w*.68,9)],'strap',8,(x,y-5,z),rx(-.24),caps=(False,True))
        self.shell([(26,24,26),(33,24,25),(41,22,23)],['strap','gold'],7,(x,0,0),caps=False)
    def arm(self,s,a):
        x=s*94
        self.j=a
        self.shell([(-132,21,23),(-112,24,23),(-85,30,32,4),(-55,31,34,6),
                    (-29,30,33),(-6,39,39),(16,31,35),(29,17,19)],
                   ['warm','skin','skin','skin','skin','skin','light'],8,(x,511,0))
        self.shell([(-48,34,36,4),(-43,35,36,4),(-34,34,36,3)],
                   ['dark','gold'],9,(x,511,0),caps=False)
        self.j=a+1
        self.shell([(-102,19,18),(-70,22,23),(-39,28,30),(-15,26,28),(12,20,21)],
                   ['skin','skin','skin','warm'],7,(x,395,0),caps=(False,True))
        self.shell([(-96,22,23),(-90,23,24),(-82,24,24),(-48,29,31),(-42,30,32)],
                   ['gold','dark','leather','gold'],7,(x,395,0),caps=False)
        self.j=a+2
        ctr=REST[self.j]
        self.ball(ctr,(26,23,29),'skin',8)
        for dz in (-17,-6,5,16):
            self.shell([(-17,11,5),(1,14,7),(16,10,5)],['warm','skin'],4,ctr+v(s*14,0,dz),phase=.5)
        self.ball(ctr+v(-s*12,10,8),(14,13,16),'light',6)

    def head(self):
        self.j=8
        self.shell([(548,17,19,31),(553,28,28,24),(570,38,40,13),
                    (585,43,45,8),(601,44,44,7),(621,43,44,5),(634,36,36,4)],
                   ['warm','skin','skin','skin','skin','warm'],12)
        # Angular eyes and eyebrows above a hooked nose and clenched teeth.
        for s in (-1,1):
            def mask(c,points):
                self.panel(c,[(s*x,y,z) for x,y,z in points])
            mask('warm',[(4,592,53),(32,607,47),(35,586,43),(11,578,53)])
            mask('ink',[(4,591,55),(33,599,47),(26,582,49),(10,582,56)])
            mask('eye',[(7,590,56),(30,596,49),(24,583,51),(12,584,57)])
            mask('iris',[(11,592,57),(21,594,54),(19,584,56),(12,584,58)])
            mask('ink',[(12,591,58),(18,592,57),(17,584,58),(13,584,59)])
            mask('teeth',[(15,590,58.5),(18,590,57.5),(17,588,57.5)])
            mask('skin',[(4,594,51),(9,590,56),(10,579,55),(0,575,53)])
            mask('ink',[(3,595,55),(29,607,47),(36,604,44),(30,599,49),(5,589,57)])
            mask('light',[(5,596,54),(31,608,47),(20,606,49)])
            mask('light',[(12,579,54),(32,582,45),(21,575,51)])
            mask('skin',[(0,593,54),(0,575,67),(10,574,54)])
            mask('warm',[(0,575,67),(10,574,54),(0,571,55)])
            mask('ink',[(0,570,56),(17,569,53),(23,561,50),(0,558,55)])
            mask('teeth',[(0,568,57),(16,567,54),(19,563,53),(0,562,57)])
            mask('warm',[(0,556,54),(12,558,53),(0,554,54)])
            mask('skin',[(0,558,55),(23,561,50),(23,562,39),(0,553,51)])
            mask('warm',[(0,570,56),(16,569,53),(19,572,42),(0,573,53)])
            # Locks behind the cheek guard.
            for i in range(3):
                x=s*(37-i*10)
                z=-15-i*12
                self.blade([((x,602,z+12),(x,608,z-9),s*9*X),
                            ((x,580,z+8),(x,575,z-18),s*13*X),
                            ((x,564,z-4),(x,562,z-24),s*8*X),
                            ((x,569,z-36),(x,568,z-36),s*.4*X)],
                           ['blond','curl','curl','blond'])
    def helmet(self):
        self.j=8
        self.shell([(603,51,55,1),(608,53,57,1),(616,52,56,1),(637,44,46),
                    (649,29,32),(655,10,17)],['dark','gold','bronze','gold','bronze'],12)
        # Brow comes down at the nose and flares toward the temples.
        for s in (-1,1):
            def plate(c,points): self.panel(c,[(s*x,y,z) for x,y,z in points])
            plate('dark',[(0,600,60),(38,608,46),(46,600,34),(31,604,48),(0,597,60)])
            plate('gold',[(0,600,61),(34,607,47),(44,604,42),(32,616,49),(0,614,60)])
            plate('rim',[(0,611,61),(34,614,49),(42,610,44),(31,618,49),(0,615,60)])
            plate('bronze',[(0,617,58),(33,621,45),(0,646,37)])
            plate('rim',[(0,618,59),(0,646,38),(6,633,50)])
            plate('bronze',[(48,616,18),(53,605,-8),(46,575,-46),(46,578,8)])
            plate('dark',[(44,608,35),(52,604,11),(43,575,23),(26,548,44),(25,578,42)])
            plate('dark',[(28,548,45),(25,551,31),(32,579,19),(40,594,18),(45,576,24)])
            plate('gold',[(44,612,36),(54,605,14),(45,576,24),(28,548,45),(29,576,46)])
            plate('bronze',[(43,603,38),(53,600,21),(44,576,28),(32,555,44),(32,577,45)])
            plate('rim',[(44,608,39),(30,578,47),(28,549,46),(27,581,46)])
            plate('dark',[(51,599,4),(45,584,-46),(39,575,-52),(49,579,-15)])
            plate('gold',[(50,603,4),(48,586,-46),(39,582,-56),(53,584,-16)])
            self.ball((s*51,602,17),(5,10,10),'dark',7)
            self.ball((s*55,602,17),(4,7,7),'rim',6)
        self.shell([(641,11,47),(655,13,39),(665,12,31),(673,12,34)],
                   ['dark','bronze','gold'],10)
        # Layered, swept horsehair crest. Upper and lower paths taper independently.
        self.blade([((0,662,39),(0,674,51),8*X),
                    ((0,655,1),(0,712,24),18*X),
                    ((0,646,-34),(0,730,-38),22*X),
                    ((0,641,-61),(0,723,-93),21*X),
                    ((0,627,-111),(0,694,-146),15*X),
                    ((0,627,-147),(0,652,-185),9*X),
                    ((0,639,-212),(0,640,-212),.5*X)],
                   ['crest','plume','plume','crest'])
        for s in (-1,1):
            self.blade([((s*8,661,30),(s*9,674,39),s*4*X),
                        ((s*15,684,-12),(s*14,709,15),s*10*X),
                        ((s*18,694,-53),(s*14,727,-38),s*9*X),
                        ((s*15,686,-92),(s*15,713,-94),s*8*X),
                        ((s*11,680,-152),(s*11,683,-152),s*1*X)],
                       ['plume','flame','plume','crest'])
            self.blade([((s*10,658,-21),(s*14,675,-20),s*7*X),
                        ((s*13,631,-59),(s*18,670,-66),s*10*X),
                        ((s*12,616,-91),(s*18,645,-116),s*6*X),
                        ((s*12,615,-147),(s*17,634,-148),s*4*X),
                        ((s*16,628,-176),(s*15,628,-176),s*1*X)],
                       ['root','plume','crest','root'])
    def shield(self):
        self.j=6
        ctr=REST[6]-Y*9
        self.shell([(-40,7,7),(-33,7,7), (46,7,7)],'ash',6,ctr)
        for y in (-38,42):
            self.shell([(0,9,9),(34,10,10)],'dark',6,ctr+y*Y,rx(pi/2))
        # Hammered convex dish. Circumferential hoops return to the face.
        self.shell([(29,44,44),(25,53,53),(13,106,106),(9,111,111),(8,127,127),(8,132,132)],
                   ['bronze','leather','dark','strap','gold'],20,ctr,rx(pi/2),caps=(True,False))
        # Outer lip and domed sun face share the same 20-sided boundary.
        self.shell([(8,132,132),(14,141,141),(31,143,143),(39,135,135),
                    (39,127,127),(36,122,122),(41,119,119),(54,77,77),(63,27,27)],
                   ['dark','bronze','gold','rim','gold','dark','navy','navy'],
                   20,ctr,rx(pi/2),caps=(False,True))
        self.badge(ctr)
    def badge(self,ctr):
        def emblem(c,pts):
            self.panel(c,[ctr+v(x,y,65.5-.00166*(x*x+y*y)) for x,y in pts])
        def radial(t,r):
            return (r*cos(t),r*sin(t)+6)
        for i in range(14):
            t=pi*i/14
            emblem('sun',[(0,6),radial(t,45),radial(t+pi/14,45)])
        for i in range(7):
            t=pi*(i+.5)/7
            emblem('sunglow',[radial(t-.17,52),radial(t,102 if i%2 else 91),radial(t+.17,52)])
        def wave(t,edge):
            return (t*105,-34-14*sin(t*pi)-edge*(1-t*t)**.6*32+edge*8*(1-t*t))
        for i in range(16):
            t=i/8-1
            emblem('pale',[wave(t,0),wave(t,1),wave(t+.125,1),wave(t+.125,0)])
        # The wide rim stays plain so the emblem reads at match size.
    def spear(self):
        self.j=12
        p=REST[12]
        self.shell([(-314,2,2),(-283,11,11),(-274,9,9),(-54,7,7),(-46,10,10),
                    (47,10,10),(58,8,8),(338,7,7),(343,10,10),(357,11,11),(365,8,8)],
                   ['steel','gold','ash','gold','strap','gold','ash','bronze','gold','steel'],
                   6,p,rx(pi/2))
        self.blade([(p+v(0,-8,355),p+v(0,8,355),X*7),
                    (p+v(0,-22,384),p+v(0,22,384),X*18),
                    (p+v(0,-14,413),p+v(0,14,413),X*12),
                    (p+v(0,-.7,471),p+v(0,.7,471),X*.5)],
                   ['metal','silver','silver','steel'])

def mesh(model):
    coords=np.asarray(model.vert)
    which=coords[:,0].astype(int)
    faces=[[a,b,c,*swatch(k),int(k in {'bronze','dark','gold','rim','steel','metal','silver'})]
           for a,b,c,k in model.faces]
    def points(slot):
        m=pose(slot)[which]
        return np.einsum('nij,nj->ni',m[:,:,:3],coords[:,1:])+m[:,:,3]
    return dict(name='Achilles',f=faces,poses={s:points(s).round(3).tolist() for s in SLOTS})
