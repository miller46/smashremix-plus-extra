"""Fire cels and laser streaks in side coordinates (forward, up, depth)."""
from math import sin,cos,pi
import numpy as np

def strip(knots,color,depth):
    # Each knot specifies forward position, center height, vertical half-width.
    for (x,y,r),(a,b,s) in zip(knots,knots[1:]):
        v=[(x,y-r,depth),(a,b-s,depth),(a,b+s,depth),(x,y+r,depth)]
        for i,j,k in ((0,1,2),(0,2,3)):
            if (a!=x and (s if j==1 else r)):
                yield np.array([v[i],v[j],v[k]]),color

def sparks(x,y,d,size,c):
    yield from strip([(x-size,y-10,0),(x,y,10),(x+size*.45,y+14,0)],c,d)

def flame(cell):
    # The leading edge rides the projectile center. The blue wake breaks up
    # into staggered tongues that change shape each pair of ticks.
    cycle=pi*cell/2
    core=(231,255,255);ice=(89,240,255);blue=(16,142,255);indigo=(36,65,242)
    for i,(dy,reach,tilt) in enumerate([(54,308,81),(-49,290,-33),(0,384,24)]):
        a=cycle+i*2.1
        l=reach+44*sin(a)
        def tongue(f):
            return [(104*f,0,0),(57*f,dy*.48,57*f),(-45,dy,67*f),
                    (-118,dy+23*cos(a),49*f),(-l*.62,dy+tilt*.31+30*sin(a),27*f),
                    (-l*.82,dy+tilt*.58+31*cos(a),14*f),(-l*f,dy+tilt+27*sin(a),0)]
        yield from strip(tongue(1),indigo,0)
    for i,(dy,rise) in enumerate([(53,68),(-50,-31),(7,41)]):
        a=cycle+i*2.15
        for layer,(color,k) in enumerate(((blue,1),(ice,.72))):
            yield from strip([(109*k,0,0),(60,dy*.55,51*k),(-20,dy*.91,51*k),
                (-103,dy+14*sin(a),35*k),(-150,dy+rise*.3+19*cos(a),20*k),
                (-193*k-82+37*sin(a),dy+rise+23*sin(a),0)],color,3+3*layer)
    yield from strip([(77,0,0),(41,3,47),(-5,3,57),(-54,13,43),(-104,6,22),
                       (-162,24+18*cos(cycle),0)],core,10)
    yield from strip([(17,5,0),(-34,-38,22),(-119,-58+12*sin(cycle),0)],core,11)
    for i in range(7):
        a=cycle+i*3.87
        yield from sparks(-126-i*41+22*sin(a),(-1 if i%2 else 1)*(106+27*cos(a))+23,
                          14,20+11*cos(a),ice if i%3 else blue)

def jet():
    for i,(y,z) in enumerate([(138,435),(-90,414),(43,570)]):
        for d,(c,w) in enumerate([((25,69,253),1),((12,161,255),.8),((87,239,255),.57)]):
            yield from strip([(-28,0,28*w),(93,y*.22,52*w),(178,y*.6,63*w),
                          (247,y*.4,43*w),(z*.74,y*.68,23*w),(z*(.68+.32*w),y,0)],c,d*5)
    yield from strip([(-20,0,15),(76,6,28),(131,25,23),(223,9,26),(347,46,0)],(234,255,255),17)
    yield from strip([(35,5,0),(151,-26,21),(255,-38,0)],(168,250,255),16)
    for x,y in ((169,120),(254,-106),(350,141),(435,-44),(499,101)):
        yield from sparks(x,y,16,26,(54,189,255))

def laser():
    # Unbroken white rail, fine contrasting outer rails and a diffracted flash.
    ruby=(255,56,42);gold=(255,183,31);white=(255,255,240);lemon=(255,245,113)
    for d,(c,w,x) in enumerate(((ruby,52,2096),(gold,42,2130),(lemon,32,2175),(white,22,2210))):
        yield from strip([(-10,0,w*.35),(85,0,w),(2030,0,w),(x,0,0)],c,d*5)
    for sign in (-1,1):
        for x,y,l in [(148,88,528),(936,76,871),(1856,83,352)]:
            yield from strip([(x,sign*y,0),(x+l*.34,sign*y,6),(x+l,sign*y,0)],gold,6)
        yield from strip([(60,0,0),(127,sign*76,32),(180,sign*238,0)],gold,19)
        yield from strip([(53,0,0),(118,sign*64,19),(153,sign*197,0)],white,22)
        yield from strip([(62,0,0),(143,sign*35,38),(365,sign*148,0)],lemon,17)
        yield from strip([(1895,sign*33,0),(2030,sign*48,13),(2254,sign*110,0)],gold,8)
        yield from strip([(472,sign*38,0),(597,sign*121,10),(676,sign*98,3),(857,sign*43,0)],lemon,5)
        yield from strip([(1290,sign*36,0),(1450,sign*92,8),(1593,sign*46,0)],white,6)
    yield from strip([(-27,0,0),(113,0,73),(243,0,0)],white,24)

def body_fx(shape):
    # The mouth socket faces +Z. Duplicate the color layers on the reverse
    # side so the white center remains visible to either player.
    for pts,c in shape():
        for sign in (1,-1):
            x,y,z=pts.T
            yield np.stack([sign*(z+2),y,x],1),c

def cel(age):
    return age//2 if age<8 else 4+(age//2)%4

def frame(i):
    # Each of the first four cels extends to the snout without ever
    # reaching back through the head, even on a hard downward shot.
    wake=(.026,.20,.43,.68,1,1,1,1)[i]
    spread=(.28,.50,.70,.90,1,1,1,1)[i]
    def point(v):
        x,y,z=v
        return [round(float(x*(wake if x<0 else .55+.45*spread))),
                round(float(y*spread)),int(z)]
    return [[(point(v),(*col,255)) for v in face] for face,col in flame(i%4)]
