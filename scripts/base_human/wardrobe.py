"""Original garment meshes. Coordinates and colors follow body.Model.

Each cut is a static clothing sample. The same sleeves and tailoring panels
can be reused across the three reference sizes. No heads, gestures or actions.
"""
import math
from body import Model, color

# Fabric, raised trim, shirt or facing, accent, edge.
CUTS = {
    'Chambray': ('77afce','a2d4e8','f4f0d9','faf2dd','396489'),
    'Frock': ('272938','45475b','f6f0d9','151625','111325'),
    'Navy': ('293e61','496586','fff7e2','407ac9','182c48'),
    'Varsity': ('172e50','f47d30','f2eee2','ff8727','11203b'),
    'Ivory': ('f5e4bd','fff6df','332d42','9d2c44','ad8d65'),
    'Cardigan': ('bb253c','ed4952','f8f1e4','18334e','891730'),
    'Aloha': ('138c96','5ed6c5','ffdb80','ff7056','0d5663'),
}
FORMAL = ('Frock','Navy','Ivory')


def mix(a,b,t):
    return a+(b-a)*t


class Garment(Model):
    def __init__(self,cut,person):
        self.faces = []
        self.cut = cut
        self.body,self.trim,self.lining,self.accent,self.edge = CUTS[cut]
        self.b,self.w = person['build'],person['waist']
        b,w = self.b,self.w
        self.hem = {'Frock':-128,'Navy':-88,'Ivory':-91,'Aloha':-80}.get(cut,-64)
        self.sections = [(self.hem,87*w,65*w,-6),(self.hem+10,88*w,65*w,-6),
                         (-36,87*w,64*w,-5+28*(w-1)),(12,88*w,65*w,-4+56*(w-1)),
                         (67,100*b,62*b,-12),(99,102*b,55*b,-19),(116,54*b,38*b,-19)]
        fabric = [self.edge]+[self.body]*5
        self.rings(2,[(y,a,d,0,z) for y,a,d,z in self.sections],fabric,n=16)
        for j in (4,10):
            self.sleeve(j)
        if cut in FORMAL:
            self.tailoring()
        elif cut=='Varsity':
            self.vest()
        elif cut=='Cardigan':
            self.knit()
        else:
            self.shirt()

    def section(self,y):
        for a,b in zip(self.sections,self.sections[1:]):
            if y<=b[0]:
                t = max(0,(y-a[0])/(b[0]-a[0]))
                return tuple(mix(x,z,t) for x,z in zip(a[1:],b[1:]))
        return self.sections[-1][1:]

    def at(self,x,y,lift=4):
        # Horizontal coordinates are percentages of the actual section width.
        width,depth,offset = self.section(y)
        angle = math.asin(x/100)
        # Use the actual facets of the 16-sided section for surface detail.
        a = round(angle*8/math.pi)*math.pi/8
        f = (math.cos(math.pi/16)-math.sin(a)*x/100)/math.cos(a)
        return width*x/100,y,offset+depth*f+lift*.62

    def seam(self,a,b,tint):
        # Fold raised edges back into the cloth so they don't float in profile.
        c,d = [(x,y,z-12) for x,y,z in (b,a)]
        self.tri(2,(b,a,d),color(tint,.79))
        self.tri(2,(b,d,c),color(tint,.79))

    def panel(self,rows,tint,lift=4):
        # Follow the abdomen even when the front panel runs across the waist bend.
        for (y0,l0,r0),(y1,l1,r1) in zip(rows,rows[1:]):
            assert y0<y1
            left,right = l0,r0
            y = y0
            for end in [*(h for h,*_ in self.sections if y0<h<y1),y1]:
                t = (end-y0)/(y1-y0)
                nl,nr = mix(l0,l1,t),mix(r0,r1,t)
                a,b = self.at(left,y,lift),self.at(right,y,lift)
                c,d = self.at(nr,end,lift),self.at(nl,end,lift)
                if left<right:
                    self.tri(2,(a,b,c),color(tint))
                if nl<nr:
                    self.tri(2,(a,c,d),color(tint))
                if lift>=5:
                    self.seam(b,c,tint)
                    self.seam(d,a,tint)
                    if y==rows[0][0] and left<right:
                        self.seam(a,b,tint)
                    if end==rows[-1][0] and nl<nr:
                        self.seam(c,d,tint)
                left,right,y = nl,nr,end

    def both(self,rows,tint,lift=4):
        self.panel(rows,tint,lift)
        self.panel([(y,-r,-l) for y,l,r in rows],tint,lift)

    def strip(self,y0,y1,tint):
        cuts = (-90,-83,-56,-20,20,56,83,90)
        for x,z in zip(cuts,cuts[1:]):
            self.panel([(y0,x,z),(y1,x,z)],tint)

    def stud(self,x,y,tint,r=4,lift=8):
        # A small lozenge with a lit upper half.
        a,b,c,d = [self.at(x+u,y+v,lift) for u,v in [(-r,0),(0,-r),(r,0),(0,r)]]
        self.tri(2,(a,b,c),color(tint,.8))
        self.tri(2,(a,c,d),color(tint))
        if r>3:
            for p,q in ((a,b),(b,c),(c,d),(d,a)):
                self.seam(p,q,tint)

    def sleeve(self,j):
        cloth = self.lining if self.cut=='Varsity' else self.body
        b = self.b
        def make(k,rows,colors):
            self.rings(k,[(x,r*b,r*b,0,0) for x,r in rows],colors,8,True)
        if self.cut=='Aloha':
            make(j,[(-34,20),(-8,43),(57,41),(70,42),(76,39)],
                 [cloth,cloth,self.trim,self.edge])
            for angle in (.15,2.15,4.15):
                self.flower(j,28,angle,16,self.accent)
            return
        make(j,[(-33,22),(-9,40),(45,37),(101,31),(132,25)],cloth)
        if self.cut=='Chambray':
            make(j+1,[(-13,23),(10,31),(16,35),(42,34),(47,30)],
                 [cloth,cloth,self.trim,self.edge])
        else:
            cuff = self.lining if self.cut in FORMAL else self.trim
            make(j+1,[(-13,24),(10,31),(79,25),(94,24),(103,22)],
                 [cloth,cloth,self.edge if self.cut!='Varsity' else cloth,cuff])
            if self.cut in FORMAL:
                for x in (70,82):
                    self.oval(j+1,x,0,26*b,3,4,3,'d8b670',4)

    def collar(self,tint):
        self.both([(72,30,30),(91,15,40),(107,8,35),(114,26,33)],tint,10)
        self.rings(2,[(106,46*self.b,34*self.b,0,-16),(123,39*self.b,32*self.b,0,-16)],
                   tint,12)

    def shirt_v(self,tip):
        self.both([(tip,0,0),(87,0,34),(113,0,35)],self.lining,5)
        self.collar(self.lining)

    def tie(self,bow=False):
        if bow:
            self.both([(73,28,28),(78,3,30),(93,3,30),(97,27,27)],self.accent,15)
            self.panel([(78,-7,7),(93,-8,8)],self.edge,18)
            if self.cut=='Navy':
                for x in (-22,-13,13,22):
                    self.stud(x,84 if abs(x)==13 else 89,'ffffff',2.4,18)
        else:
            self.panel([(19,0,0),(30,-10,10),(79,-5,5)],self.accent,9)
            self.panel([(77,-5,5),(91,-12,12),(96,-9,9)],self.accent,12)

    def tailoring(self):
        frock = self.cut=='Frock'
        self.shirt_v(12)
        self.tie(self.cut!='Ivory')
        self.both([(5,2,2),(42,12,31),(79,25,59),(88,32,45)],self.trim,9)
        self.both([(79,26,26),(93,28,58),(110,33,42)],self.trim,11)
        self.both([(6,1,3),(46,13,16),(81,26,29)],self.edge,12)
        self.panel([(self.hem+4,-2,2),(7,-2,2)],self.edge,6)
        self.panel([(46,41,67),(57,44,53),(62,48,48)],'fff9ec' if self.cut!='Ivory' else self.accent,9)
        self.panel([(43,37,68),(49,37,68)],self.trim,11)
        for side in (-1,1):
            x = side*52
            for l,r in ((x-17,x),(x,x+17)):
                self.panel([(-45,l,r),(-36,l,r)],self.edge,7)
        for x in ([0] if frock else [-18,18]):
            for y in ([6,-17,-40,-63] if frock else [5,-21,-47]):
                self.stud(x,y,'a99978' if frock else 'ceaa68' if self.cut=='Navy' else '614237',5)

    def vest(self):
        self.shirt_v(41)
        self.both([(26,0,4),(85,35,45),(109,37,45)],self.trim,10)
        self.both([(40,0,5),(86,30,36),(109,33,38)],self.lining,13)
        self.both([(68,22,22),(87,4,32),(105,10,29)],'b5bdc7',15)
        self.strip(-30,-23,self.lining)
        self.strip(-21,-4,self.accent)
        self.strip(-2,4,self.lining)
        self.rings(2,[(self.hem,89*self.w,67*self.w,0,-6),
                      (self.hem+7,89*self.w,67*self.w,0,-6)],self.trim,16)

    def knit(self):
        self.shirt_v(29)
        self.tie()
        self.both([(19,0,8),(88,30,40),(111,34,41)],self.trim,12)
        self.panel([(-59,-5,5),(26,-5,5)],self.edge,6)
        self.panel([(-57,-1.8,1.8),(24,-1.8,1.8)],'dce2db',9)
        self.panel([(10,-3,4),(26,-3,4)],'ffe2a1',12)
        self.both([(-43,39,44),(-10,57,63)],self.trim,7)
        self.strip(-54,-48,self.trim)

    def shirt(self):
        self.both([(55,0,0),(109,0,30)],self.edge,5)
        self.collar(self.trim)
        self.panel([(self.hem+6,-4,4),(58,-4,4)],self.edge,5)
        for y in (-40,-14,12,38):
            self.stud(0,y,'fbf3d7',3.4)
        if self.cut=='Chambray':
            for side in (-1,1):
                x = 45*side
                self.panel([(0,x,x),(10,x-18,x+18),(49,x-18,x+18)],self.edge,5)
                self.panel([(5,x,x),(12,x-15,x+15),(43,x-15,x+15)],self.body,8)
                self.panel([(30,x,x),(35,x-19,x+19),(49,x-19,x+19)],self.trim,10)
                self.stud(x,39,self.lining,3,13)
        else:
            for i in range(8):
                for k,y in enumerate((-42,17,69)):
                    angle = (i+.5)*math.tau/8+(.09 if k==1 else 0)
                    if k==2 and abs(math.sin(angle))<.34 and math.cos(angle)>0:
                        continue
                    self.flower(2,y if k!=2 else 58,angle,19 if k!=2 else 13,
                                self.lining if (i+k)%3==0 else self.accent)

    def flower(self,j,y,angle,r,tint):
        # Five split petals wrap around the front, back and short sleeves.
        def point(a,rad,offset=0):
            t = angle+math.cos(a)*rad/(39*self.b if j!=2 else 81*self.b)
            h = y+math.sin(a)*rad
            if j!=2:
                size = 42*self.b+offset
                return h,size*math.cos(t),size*math.sin(t)
            width,depth,z = self.section(h)
            return (width+2+offset)*math.sin(t),h,z+(depth+2+offset)*math.cos(t)
        for k in range(5):
            a = k*math.tau/5+angle
            v = [point(a,0),point(a-.43,r*.78),point(a,r),point(a+.43,r*.75)]
            for tri in ((0,1,2),(0,2,3)):
                self.tri(j,[v[i] for i in tri],color(tint))
        v = [point(a*math.pi/2,r*.32,2) for a in range(4)]
        for tri in ((0,1,2),(0,2,3)):
            self.tri(j,[v[i] for i in tri],color('fff9da'))
