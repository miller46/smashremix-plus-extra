"""The winged spear, study 13. Cut the fret and raised inlays directly into the mesh."""
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'study'),str(HERE.parents[2])]
from body import *
OUT=ROOT/'artifacts/achilles/redesign/motion'
WORK=OUT/'workspace'
DEST=WORK/'extra_characters/Achilles'
P.update(key='ffca54',point='fff3d1',facet=('ffa42a','ff3330'))

class Panoply(Model):
    def shield(self):
        self.disc_start=len(self.vert)
        super().shield()

    def spear(self):
        self.shaft_start=len(self.vert)
        super().spear()

    def blade(self,edges,colors):
        if self.j==12:self.point_start=len(self.vert)
        super().blade(edges,colors)

    def badge(self,ctr):
        def panel(ink,xy,rise=0):
            self.panel(ink,[ctr+v(x,y,67+rise-.00166*(x*x+y*y)) for x,y in xy])
        for i in range(15):
            def line(x,y):
                a=2*pi*(i+x/4)/15
                r=111-y*7.1
                return r*sin(a),r*cos(a)
            def bar(x,y,w,h):
                a,b=x-.22,y-.34
                c,d=x+w+.22,y+h+.34
                panel('key',[line(a,b),line(c,b),line(c,d),line(a,d)])
            for spec in [(0,0,0,3),(0,0,3,0),(3,0,0,2),(1,2,2,0),(1,1,0,1),(1,1,1,0),(1,3,3,0)]:
                bar(*spec)
        def relief(*xy,ink='key',s=1):
            panel(ink,[(.74*x*s,-.74*y) for x,y in xy],0 if ink=='key' else 3)
        for s in (-1,1):
            relief((31,-19),(103,-40),(94,-23),(78,-11),(59,-4),(39,0),(29,0),s=s)
            relief((32,7),(92,-5),(81,9),(60,20),(30,27),s=s)
            relief((28,34),(71,24),(55,41),(26,54),s=s)
            relief((45,-15),(103,-40),(85,-24),ink='point',s=s)
            relief((0,-110),(29,-44),(18,-6),(11,1),(0,1),s=s)
        relief((-11,0),(11,0),(9,87),(0,106),(-9,87))
        relief((0,-110),(0,-9),(-24,-43),ink='point')
        for y in [20,42]:
            relief((-14,y),(14,y-8),(14,y+2),(-14,y+10),ink='point')
        relief((0,-83),(18,-43),(0,-8),ink='facet')

model=Panoply()
coords=np.array(model.vert)
