"""Monochrome HUD masks on the game's 32-unit grid."""
from io import BytesIO
from math import cos,sin,pi
from PIL import Image,ImageDraw

def icons():
    for name in ('Boris','SubZero','Skellington','CuChulainn','Zangief'):
        image=Image.new('L',(256,256))
        pen=ImageDraw.Draw(image)
        def points(values):
            return [(round(8*x),round(8*y)) for x,y in values]
        def poly(*pairs,ink=255):
            pen.polygon(points(pairs),fill=ink)
        def path(w,*pairs,ink=255):
            pen.line(points(pairs),fill=ink,width=round(w*8),joint='curve')
        def oval(x,y,w,h,ink=255):
            pen.ellipse(points([(x-w,y-h),(x+w,y+h)]),fill=ink)
        def polar(r,a):
            return 16+r*cos(a),16+r*sin(a)
        if name=='Boris':
            # GoldenEye gun sight, seven and twin slanted rings.
            oval(16,16,13,13)
            oval(16,16,10.8,10.8,0)
            for i in range(4):
                path(1.9,polar(8,i*pi/2),polar(16,i*pi/2))
            poly((0,10),(32,10),(32,22),(0,22),ink=0)
            for x in (2,11):
                poly((x,19),(x+2,13),(x+4,11),(x+9,11),(x+10,13),(x+8,19),(x+6,21),(x+1,21))
                poly((x+3,19),(x+5,13),(x+7,13),(x+5,19),ink=0)
            poly((22,11),(32,11),(24,21),(20,21),(26,14),(21,14))
        elif name=='SubZero':
            # Six frozen branches and a negative-space crystal.
            for i in range(6):
                a=pi/6+i*pi/3
                path(2.6,polar(2,a),polar(15.6,a))
                path(2.3,polar(13,a-.38),polar(8,a),polar(13,a+.38))
            poly(*(polar(6,i*pi/3) for i in range(6)))
            poly(*(polar(3,i*pi/3) for i in range(6)),ink=0)
        elif name=='Skellington':
            oval(16,16,15,14)
            for s in (-1,1):
                poly((16+2*s,12),(16+8*s,8),(16+12*s,9),(16+11*s,15),
                     (16+7*s,18),(16+3*s,17),ink=0)
                path(1.15,(16+s,17),(16+2*s,20),ink=0)
            path(1.6,(2,17),(6,21),(12,24),(19,24),(26,21),(30,17),ink=0)
            for x,y in [(6,21),(10,23),(14,24),(18,24),(22,23),(26,21)]:
                path(1.25,(x-.5,y-2),(x+.5,y+2),ink=0)
        elif name=='CuChulainn':
            # Round shield, boss and a barbed spear across the face.
            oval(14,18,12.8,12.8)
            oval(14,18,10.5,10.5,0)
            oval(14,18,8.6,8.6)
            oval(14,18,5.7,5.7,0)
            oval(14,18,3.7,3.7)
            path(5.8,(1,31),(26,6),ink=0)
            path(2.8,(1,31),(26,6))
            poly((31,1),(17,7),(21,8),(17,12),(20,15),(24,11),(25,15))
        else:
            # Double-plated wrestling belt with a cut-out star.
            poly((1,8),(8,10),(16,7),(24,10),(31,8),(31,24),(23,22),(16,26),(9,22),(1,24))
            for x in (3.5,28.5):
                for y in (13,19):
                    oval(x,y,1.3,1.3,0)
            oval(16,16,10.8,13.2,0)
            oval(16,16,9.5,12)
            poly(*(polar(8.5 if i%2==0 else 3.8,i*pi/5-pi/2) for i in range(10)),ink=0)
        buf=BytesIO()
        image.resize((32,32),Image.Resampling.BOX).save(buf,'PNG')
        yield name,buf.getvalue()
