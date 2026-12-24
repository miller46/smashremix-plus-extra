"""Static, independently editable props for the clothing display."""
import math

from body import Model, color


class Prop(Model):
    def __init__(self,style):
        self.faces = []
        getattr(self,style)()

    def patch(self,points,z,tint):
        for i in range(1,len(points)-1):
            a,b,c = points[0],points[i],points[i+1]
            if (b[0]-a[0])*(c[1]-a[1])<(b[1]-a[1])*(c[0]-a[0]):
                b,c = c,b
            self.tri(2,[(x,y,z) for x,y in (a,b,c)],color(tint))

    def Stovepipe(self):
        self.rings(2,[(-65,99,98,0,0),(-60,101,101,0,0),(-56,98,98,0,0)],
                   ['131621','41445a'],16)
        self.rings(2,[(-57,65,69,0,0),(-51,66,70,0,0),(-27,65,69,0,0),
                      (-23,63,67,0,0),(65,68,72,0,0),(70,66,70,0,0)],
                   ['222538','42455c','1d1e2a','292d40','51556b'],16)

    def Fedora(self):
        self.rings(2,[(-36,110,104,0,0),(-31,114,108,0,0),(-27,112,106,0,0)],
                   ['a48460','f9e9c7'],16)
        self.rings(2,[(-28,74,75,0,0),(-23,76,75,0,0),(-5,75,74,0,0),
                      (-2,74,73,0,0),(34,67,66,0,-6),(41,62,59,0,-7),
                      (42,44,50,0,-8),(31,37,43,0,-7)],
                   ['f8edd2','372940','574055','e8d6af','f8edd2','fff3d6','b79f80'],14)
        self.box(2,-73,-13,10,5,10,14,'3c2432')

    def Aviators(self):
        for s in (-1,1):
            self.box(2,s*71,10,-36,3,4,54,'362f3c')
            for z,scale,tint in [(19,1.11,'ad7536'),(21,1.05,'ffd784'),(22,1,'192336')]:
                self.patch([(s*(39+x*scale),y*scale) for x,y in [
                    (-28,6),(-18,15),(24,15),(33,8),(30,-9),(15,-23),
                    (0,-25),(-17,-17)]],z,tint)
            self.patch([(s*x,y) for x,y in [(16,6),(22,12),(59,12),(46,7)]],24,'577797')
            self.patch([(s*x,y) for x,y in [(49,-13),(57,-15),(65,-9),(66,2)]],24,'344563')
        self.box(2,0,13,16,20,2,3,'dda155')
        self.box(2,0,3,17,16,2,3,'f7d490')

    def Palette(self):
        self.rings(2,[(-5,96,67,0,0),(0,99,70,0,0),(5,98,68,0,0)],
                   ['8b492d','e8a765'],16)
        # Stand the oval vertically for display.
        self.faces = [(j,[(x,-z,y) for x,y,z in pts],tint,uv) for j,pts,tint,uv in self.faces]
        self.oval(2,-42,-21,5,18,14,3,'824d30',8)
        for i,tint in enumerate(['fff2d0','ffbd35','ef5735','c9345a','326ac7','227461','142b44']):
            a = math.pi*.97-i*.62
            self.oval(2,77*math.cos(a),49*math.sin(a),9,12,10,6,tint,7)
        self.patch([(-14,-55),(46,83),(53,80),(-5,-57)],21,'652f1f')
        self.patch([(30,45),(46,80),(54,77),(40,42)],22,'c4d3cf')
        self.patch([(43,76),(42,102),(62,94),(54,72)],23,'244140')
        self.patch([(42,102),(42,91),(59,86),(62,94)],24,'4b9971')

    def Pines(self):
        self.box(2,0,0,0,124,91,6,'89523b')
        self.box(2,0,0,7,121,88,3,'edb779')
        self.box(2,0,0,11,116,83,2,'ffeed2')
        self.patch([(-110,76),(110,76),(110,8),(-110,8)],15,'e4a484')
        self.patch([(-110,76),(110,76),(110,59),(-110,40)],16,'9099bc')
        self.oval(2,61,41,16,18,18,3,'fff2b9',10)
        self.patch([(-110,26),(-83,42),(-47,11),(-110,6)],19,'907985')
        for x,y,w in [(-30,61,54),(7,39,46),(75,18,35)]:
            self.patch([(x-w,6),(x,y),(x+w,6)],20,'495777')
            self.patch([(x-4,6),(x,y),(x+w,6)],21,'7e8299')
            self.patch([(x-w*.46,y*.55),(x,y),(x+w*.43,y*.59),(x+4,y*.71)],22,'fff1d4')
        self.patch([(-110,12),(-33,4),(110,10),(110,-76),(-110,-76)],23,'5fa5ae')
        for x,y,size in [(55,-5,28),(63,-14,17),(45,-22,36),(27,-35,22),(-42,-15,35)]:
            self.patch([(x-size,y),(x+size,y+1),(x-size*.3,y-3)],24,'b6d7c7')
        self.patch([(-110,0),(30,-61),(110,-72),(110,-76),(-110,-76)],25,'214942')
        self.patch([(110,-16),(110,-76),(-34,-76)],26,'193d41')
        for x,y,h in [(-87,-34,85),(-63,-51,64),(89,-56,83),(65,-63,55),(42,-69,39)]:
            self.patch([(x-3,y),(x+3,y),(x,y+h)],27,'462b2a')
            for k in range(3):
                top = y+h*(1-k*.21)
                width = h*(.11+.041*k)
                bottom = top-h*.43
                self.patch([(x,top),(x+width,bottom),(x-width,bottom)],28+k*2,'153239')
                self.patch([(x,top),(x+width,bottom),(x+1,bottom+4)],29+k*2,'386c56')
