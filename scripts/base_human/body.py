"""Original segmented street clothes. All dimensions are joint-local model units."""
import math

WHITE = 'fff4df'
INK = '211f34'


def color(hex_color, light=1.0):
    return tuple(min(255,round(v*light)) for v in bytes.fromhex(hex_color))+(255,)


class Model:
    def __init__(self, person):
        self.p = person
        self.faces = []
        self.head = person['head']
        self.torso()
        self.face()
        for side, arm, leg in [(1,4,16),(-1,10,21)]:
            self.limbs(side,arm,leg)

    def tri(self, j, points, tint, uv=None):
        if j == 8:
            # A modest yaw toward the opponent counteracts the guard's rearward glance.
            co,si = math.cos(.31),math.sin(.31)
            points = [(6+self.head*(x*co+z*si), 35+(y-35)*self.head,
                       17+self.head*(z*co-x*si)) for x,y,z in points]
        self.faces.append((j,points,tint,uv))

    def rings(self,j,layers,colors,n=8,long=False):
        """Build horizontal elliptical bands. On limbs the long axis is local X."""
        if isinstance(colors,str):
            colors = [colors]*(len(layers)-1)
        def point(row,i):
            height,w,d,x,z = row
            a = (i+.5)*math.tau/n
            p = (x+w*math.sin(a),height,z+d*math.cos(a))
            return (p[1],p[2],p[0]) if long else p
        rows = [[point(r,i) for i in range(n)] for r in layers]
        for row,(lo,hi) in enumerate(zip(rows,rows[1:])):
            for i in range(n):
                k = (i+1)%n
                a,b,c,d = lo[i],lo[k],hi[k],hi[i]
                t = math.cos((i+1)*math.tau/n-.52)
                shade = .98 if t>.6 else .87 if t>-.2 else .72
                if not long and layers[row][1]>layers[row+1][1]*1.2:
                    shade = min(1.08,shade+.12)
                tint = color(colors[row],shade)
                self.tri(j,(a,b,c),tint)
                self.tri(j,(a,c,d),tint)
        for i in range(1,n-1):
            self.tri(j,(rows[0][0],rows[0][i+1],rows[0][i]),color(colors[0],.66))
            self.tri(j,(rows[-1][0],rows[-1][i],rows[-1][i+1]),color(colors[-1],1.05))

    def oval(self,j,x,y,z,w,h,d,tint,n=6):
        self.rings(j,[(y-h,w*.57,d*.57,x,z),(y,w,d,x,z),
                      (y+h,w*.65,d*.65,x,z)],tint,n)

    def box(self,j,x,y,z,w,h,d,tint):
        self.rings(j,[(y-h,w*1.414,d*1.414,x,z),(y+h,w*1.414,d*1.414,x,z)],tint,4)

    def torso(self):
        p = self.p
        b,w = p['build'],p['waist']
        pants,shirt,trim = p['pants'],p['shirt'],p['trim']
        self.rings(1,[(-128,57*b,44*b,0,-13),(-89,82*b,55*b,0,-11),
                      (-56,80*w,56*w,0,-9),(-41,78*w,57*w,0,-9)],
                   [pants,pants,INK])
        # Room around the abdomen comes from the front of the jacket.
        belly = (w-1)*56
        self.rings(2,[(-72,79*w,58*w,0,-9),(-58,84*w,62*w,0,-8),
                      (-39,86*w,64*w,0,-5+belly*.5),(12,87*w,64*w,0,-4+belly),
                      (67,99*b,61*b,0,-12),(99,101*b,54*b,0,-19),
                      (117,53*b,36*b,0,-19)],[INK,shirt,shirt,shirt,shirt,shirt],10)
        self.rings(2,[(105,56*b,40*b,0,-18),(118,49*b,37*b,0,-18),
                      (124,39*b,33*b,0,-18)],[trim,INK])
        self.rings(7,[(-6,28*b,26*b,0,6),(36,30*b,26*b,0,13),
                      (58,33*b,29*b,0,16)],p['skin'])
        # The cloth badge follows the chest curve without crossing a joint.
        center = 0 if not p['jacket'] else -42
        top = -12+61*b*.951
        bottom = -4+belly+64*w*.951
        q = [(center-21,21,bottom*.84+top*.16+4),(center+21,21,bottom*.84+top*.16+4),
             (center+21,63,top*.93+bottom*.07+4),(center-21,63,top*.93+bottom*.07+4)]
        uv = [(.03,.03),(.97,.03),(.97,.97),(.03,.97)]
        for idx in [(0,1,2),(0,2,3)]:
            self.tri(2,[q[k] for k in idx],color('ffffff'),[uv[k] for k in idx])
        if p['jacket']:
            # Contrast zipper and snap tabs, attached to the same rigid section.
            for y0,y1,z0,z1 in [(-65,-39,-8+62*w*.95,-5+belly*.5+64*w*.95),
                                 (-39,12,-5+belly*.5+64*w*.95,bottom),
                                 (12,67,bottom,top),(67,99,top,-19+54*b*.95)]:
                a,d = (-5,y0,z0+4),(5,y0,z0+4)
                c,e = (5,y1,z1+4),(-5,y1,z1+4)
                self.tri(2,(a,d,c),color(WHITE))
                self.tri(2,(a,c,e),color(WHITE))
            self.box(2,0,65,top+7,6,10,4,trim)

    def limbs(self,side,a,h):
        p = self.p
        b = p['build']
        skin,shirt,trim,pants = p['skin'],p['shirt'],p['trim'],p['pants']
        coat = p['jacket']
        # Overlapping cuffs cover the whole elbow and knee through flexion.
        sleeve = 41*b if coat else 34*b
        self.rings(a,[(-33,21*b,21*b,0,0),(-9,sleeve,sleeve,0,0),
                      (43,sleeve,sleeve,0,0),(55,sleeve*.98,sleeve*.98,0,0),
                      (102,29*b,29*b,0,0),(135,22*b,22*b,0,0)],
                   [shirt,shirt,trim,shirt if coat else skin,shirt if coat else skin],7,True)
        self.rings(a+1,[(-17,22*b,22*b,0,0),(18,30*b,30*b,0,0),
                        (75,24*b,24*b,0,0),(94,24*b,24*b,0,0),(113,19*b,19*b,0,0)],
                   [shirt if coat else skin,shirt if coat else skin,trim,INK],7,True)
        self.rings(a+2,[(-7,18,18,0,0),(15,28,28,0,-4),(37,27,27,0,-4),
                        (53,18,21,0,-3)],skin,6,True)
        self.oval(a+2,18,-14,side*18,15,14,13,skin,5)
        self.rings(h,[(-30,34*b,33*b,0,0),(16,48*b,47*b,0,0),
                      (117,38*b,37*b,0,0),(177,31*b,32*b,0,0)],pants,8,True)
        self.rings(h+1,[(-20,30*b,31*b,0,0),(42,38*b,36*b,0,0),
                        (133,27*b,27*b,0,0),(152,27*b,27*b,0,0),
                        (180,22*b,24*b,0,0)],[pants,pants,shirt,WHITE],7,True)
        # Foot X points through the toe, Y down. The long flat sole has a rolled toe.
        j = h+3
        self.rings(j,[(-22,17*b,18,0,-5),(-8,25*b,21,0,-6),
                      (24,25*b,18,0,-4),(58,24*b,12,0,-1),
                      (75,17*b,8,0,-1)],[INK,shirt,shirt,WHITE],6,True)
        # The native ankle is pitched forward even in the standing pose.
        # Tilt the sole in local space to keep its full length on the floor.
        start = len(self.faces)
        self.rings(j,[(6,51,24*b,26,0),(14,51,23*b,26,0),(17,45,20*b,23,0)],
                   [WHITE,INK],8)
        for i in range(start,len(self.faces)):
            joint,points,tint,uv = self.faces[i]
            self.faces[i] = joint,[(x,y-.078*x,z) for x,y,z in points],tint,uv
        self.box(j,28,-12,0,8,6,19*b,trim)

    def face(self):
        p = self.p
        skin,hair = p['skin'],p['hair_color']
        bald = p['hair']=='bald'
        self.rings(8,[(-3,30,29,0,5),(14,44,41,0,4),(46,49,46,0,0),
                      (71,46,44,0,-2),(89,34,32,0,-3),(94,18,22,0,-2)],skin,10)
        for sign in (-1,1):
            self.oval(8,sign*45,35,0,9,15,10,skin)
            x = sign*19
            if p['glasses']:
                self.box(8,x,42,43,18,15,4,INK)
                self.box(8,x,42,47,14,11,3,'aed4dd')
                self.box(8,sign*43,43,21,4,4,24,INK)
            else:
                self.box(8,x,42,41,12,9,4,WHITE)
            self.box(8,x-sign*3,42,50 if p['glasses'] else 45,5,8,2,INK)
            self.box(8,x+sign*2,56,43,14,4,3,hair)
        self.oval(8,0,31,46,9,9,10,skin,5)
        if bald:
            self.rings(8,[(-9,31,35,0,13),(6,45,44,0,7),(23,47,44,0,4)],hair)
            self.box(8,0,13,51,14,3,3,INK)
            self.box(8,0,42,48,5,3,3,INK)
        else:
            self.box(8,0,14,45,14,3,2,'843329')
            self.rings(8,[(62,51,50,0,-3),(78,52,51,0,-4),(99,39,40,-6,-6),
                          (105,22,29,-11,-5)],hair,9)
            self.oval(8,0,48,-26,47,32,29,hair,7)
            if p['hair']=='curls':
                self.oval(8,0,91,-9,79,61,69,hair,10)
                for k in range(9):
                    angle = k*math.tau/9
                    self.oval(8,58*math.sin(angle),88+9*math.sin(3*angle),
                              -8+51*math.cos(angle),29,33,27,hair,6)
                self.oval(8,15,132,-2,38,25,46,hair)
            else:
                self.oval(8,-13,85,23,39,20,31,hair)
                self.oval(8,30,68,23,19,14,21,hair)
