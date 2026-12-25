"""Pose-driven water in joint space, speed and foam in weapon space."""
from body import *
white=(245,255,255);mist=(174,250,255);water=(12,167,241)
aqua=(37,223,253); blue=(16,106,216); deep=(19,83,186)

def ribbon(a,b,c,d,color):
    yield np.array([a,b,c]),color
    yield np.array([b,d,c]),color

def bead(center,u,v,color):
    # Rounded six-sided drops. The axes follow the tangent to the spray.
    a,b,c=map(np.asarray,(center,u,v))
    l,r=a-b,a+b
    yield np.array([l,a-.5*b+c,a-.5*b-c]),color
    yield from ribbon(a-.5*b+c,a-.5*b-c,a+.5*b+c,a+.5*b-c,color)
    yield np.array([a+.5*b+c,r,a+.5*b-c]),color

def jet():
    # Keep clear space between the rotating streams just outside the mouth.
    def rim(i,r,z):
        a=i*pi/4
        return np.array([r*cos(a),r*sin(a),z])
    for i in range(8):
        yield from ribbon(rim(i,42,-32),rim(i+1,42,-32),rim(i+.5,73,114),
                          rim(i+1.5,73,114),(water,aqua,mist,aqua)[i%4])
        yield from ribbon(rim(i,61,31),rim(i+.45,61,31),rim(i+.4,98,145+i%3*21),
                          rim(i+.62,95,158+i%3*21),white if i%2 else aqua)
        yield from bead(rim(i+.1,123,103+24*(i%3)),rim(i,10,24),rim(i+2,11,0),mist if i%2 else white)

def ring(a,r,h):
    return np.array([r*cos(a),h,r*sin(a)])

def spiral():
    # Nested currents. The crest rolls over a darker bank and sheds foam
    # along a separate outer orbit as each pull winds up.
    for k in range(3):
        start=k*2*pi/3
        def layer(i,lane):
            u=i/12
            a=start+4.46*u
            crest=sin(pi*u)**2
            r=104+466*u
            h=-80+98*u+36*sin(2*pi*u)
            return (ring(a-.12,r-92,h-11),ring(a,r+8,h+52),
                    ring(a+.1,r+42,h+61+158*crest),
                    ring(a+.2,r+28,h+78+180*crest),
                    ring(a+.31,r-16,h+59+188*crest))[lane]
        for i in range(12):
            for lane,c in enumerate((deep if i<6 else blue,water,aqua,white)):
                yield from ribbon(layer(i,lane),layer(i+1,lane),layer(i,lane+1),layer(i+1,lane+1),c)
            if 1<i<11:
                a=start+4.46*i/12
                v=layer(i,1)*.54+layer(i,2)*.46+ring(a,9,0)
                w=layer(i+1,1)*.56+layer(i+1,2)*.44+ring(a+.37,9,0)
                yield from ribbon(v,w,v+[0,19,0],w+[0,8,0],mist)
            if i in (3,5,6,8,10):
                a=start+4.46*i/12
                yield from bead(layer(i,3)+ring(a,18,35+(i%3)*25),ring(a+1.55,36,17),
                                ring(a,16,-12),white if i%2 else aqua)
        for i in range(9):
            def edge(j):
                a=start+j*.243
                h=10+115*sin(pi*j/9)**2
                return ring(a,452+11*j,h-47),ring(a,473+11*j,h+10),ring(a,480+11*j,h+28)
            a,b,c=edge(i);d,e,f=edge(i+1)
            yield from ribbon(a,b,d,e,water if i<6 else aqua)
            yield from ribbon(b,c,e,f,white if i%3 else mist)
            if i in (2,4,7):
                angle=start+i*.243
                yield from bead(c+ring(angle,37,57),ring(angle+1.4,37,18),ring(angle,12,-9),mist)

def surge():
    # A fountain with smooth parabolic breaks. The crest curls OUT and back
    # DOWN, over the sides of the updraft. No pointed ends at the crown.
    for i in range(7):
        a=i*2*pi/7
        h=513+(i*113)%236
        levels=[(-834,117,.33),(-552,198,.33),(-163,292,.31),
                (133,315,.285),(h*.76,361,.245),(h*.95,425,.235),
                (h,505,.185),(h*.94,588,.16),(h*.77,656,.13),(h*.56,678,.08)]
        def edge(j,side):
            y,r,width=levels[j]
            y+=(50+14*j)*sin(i*2.08+.61*j) if j<=3 else 0
            return ring(a+.13*min(j,5)+width*side,r+28*(i%2),y)
        for j in range(9):
            l,r,u,v=edge(j,-1),edge(j,1),edge(j+1,-1),edge(j+1,1)
            yield from ribbon(l,r,u,v,(blue,water,water,aqua,aqua,mist,white,mist,aqua)[j])
            if j<8:
                def streak(t):
                    point=edge(t,-.65+.25*sin(t+i))+ring(a+.13*min(t,5),33,0)
                    return point,point+ring(a+2.1,52+22*sin(t*2+i),6)
                yield from ribbon(*streak(j),*streak(j+1),mist if j<3 else white)
        b=a+.65
        # Broken spray above the lip, followed by descending droplets.
        for r,y,dr,dy,w,c in [(430,h+56,38,16,27,white),(543,h+64,29,-9,22,mist),
                              (687,h*.97,22,-22,19,white),(716,h*.43,13,-48,28,mist),
                              (745,h*.23,6,-31,20,aqua),(571,57,16,35,26,white)]:
            yield from bead(ring(b+.12*sin(r),r,y),ring(b,dr,dy),ring(b+1.56,w,0),c)
        for j in range(3):
            def wash(t):
                theta=a-.25+.16*t
                r=180+94*t
                y=-729+301*t+76*sin(i+t)
                return ring(theta-.09,r,y),ring(theta+.11,r,y+42)
            yield from ribbon(*wash(j),*wash(j+1),mist if j==1 else aqua)
        for j in range(3):
            yield from bead(ring(a+.19*j,444+93*j,56+96*j+87*sin(i+j)),
                            ring(a,16,31),ring(a+1.57,25,0),white if j%2==0 else mist)
        # A second shorter break around the base covers the launch.
        for j in range(5):
            def foot(k):
                t=k/5
                theta=a+.22+.26*t
                r=288+368*t
                y=-322+525*t+246*sin(pi*t)
                return ring(theta-.16,r,y),ring(theta+.16,r,y)
            yield from ribbon(*foot(j),*foot(j+1),(water,aqua,mist,white,mist)[j])

CELLS=16
def cel(age):
    return age if age<12 else 12+(age&3)

def stream(i):
    # Thin, always-connected pressure core, bordered by separate, faster
    # filaments. Advect the white caps toward the leading edge every tick.
    tail=-(35+min(12,i)*114)
    length=170-tail
    phase=i*pi/2
    def point(u,dy,z=1):
        x=tail+length*u
        y=7*sin(phase-11*u)+5*cos(8*u+phase)
        return np.array([x,y+dy,z])
    def core(j,lane):
        u=j/10
        r=.73+.27*sin(pi*u)+.074*cos(phase-15*u)
        return point(u,r*[-69,-26,33,65][lane])
    for j in range(10):
        for lane,col in enumerate((water,aqua,mist)):
            yield from ribbon(core(j,lane),core(j,lane+1),core(j+1,lane),core(j+1,lane+1),col)
    for side in (-1,1):
        for k in range(3):
            def rail(j):
                u=.03+.29*k+.111*j
                y=side*(81+17*sin(j*1.7+phase+side*k)+16*sin(phase+4*u))
                return point(u,y-12,5),point(u,y+11,5)
            for j in range(3):
                yield from ribbon(*rail(j),*rail(j+1),white if (j+k)%3==1 else aqua)
        for k in range(5):
            u=.08+.845*((k*.273+i*.25+.08*side)%1)
            y=side*(114+43*sin(k*2.6-phase))
            yield from bead(point(u,y,11),[min(length*.055,45),side*6,0],[0,8+k%3*3,0],white if k%2 else mist)
        yield from bead(point(1,side*42,13),[45,-side*10,0],[0,23,0],aqua)
    for k in range(6):
        u=.105+.79*((k*.367+i*.25)%1)
        y=(k%3-1)*28+9*sin(k+phase)
        yield from bead(point(u,y,17),[min(length*.103,125),7*sin(phase+k),0],[0,9,0],white)
    yield from bead(point(1,0,14),[48,0,0],[0,32,0],mist)

def frame(i):
    return [[([round(x) for x in v],(*c,255)) for v in tri] for tri,c in stream(i)]
