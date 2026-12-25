"""Water volumes in joint space and camera-facing whitewater in weapon space."""
from body import *
white=(241,255,255);ice=(147,242,255);water=(27,180,248);blue=(23,93,209)
aqua=(58,219,255); indigo=(23,75,183)
def fan(center,u,v,color):
    a,b,c=np.asarray(center),np.asarray(u),np.asarray(v)
    yield np.array([a-b*.7,a+c,a+b]),color
    yield np.array([a+b,a-c,a-b*.7]),color

def ribbon(a,b,c,d,color):
    yield np.array([a,b,c]),color
    yield np.array([b,d,c]),color

def jet():
    # A fluted collar begins just inside the maw. The ridge and spray
    # turn on the lip joint while the water farther out follows the shot.
    def p(i,r,z):
        a=i*pi/5
        return [r*cos(a),r*sin(a),z]
    for i in range(10):
        a=i*pi/5;x,y=cos(a),sin(a)
        yield from ribbon(p(i,59,-54),p(i+1,59,-54),p(i,103,86),p(i+1,103,86),
                          (ice,water,aqua,white,water)[i%5])
        yield np.array([p(i,89,38),p(i+1,91,48),p(i+.6,141,134+i%3*25)]),white
        yield from fan([155*x,155*y,112+i%4*22],[17*x,17*y,32],[-12*y,12*x,0],ice)
        if i%2:
            yield from fan([174*x,174*y,54],[12*x,12*y,9],[-8*y,8*x,0],white)
def ring(a,r,h):
    return np.array([r*cos(a),h,r*sin(a)])

def spiral():
    # Three interleaved banks rise from a low, dark undertow. Each wave
    # rolls over its rim and throws a separate arc of white caps.
    for k in range(3):
        start=k*2*pi/3
        def layer(i,lane):
            u=i/12
            a=start+3.94*u
            crest=sin(pi*u)**2
            r=144+428*u
            h=-58+103*u+33*sin(2*pi*u)
            return (ring(a-.09,r-97,h-14),ring(a,r+14,h+34),
                    ring(a+.10,r+23,h+59+147*crest),
                    ring(a+.21,r-5,h+64+168*crest))[lane]
        for i in range(12):
            for lane,c in enumerate((blue if i<8 else water,water if i<7 else aqua,ice if i<4 else white)):
                yield from ribbon(layer(i,lane),layer(i+1,lane),layer(i,lane+1),layer(i+1,lane+1),c)
            # Curl off the main bank into a lighter current, separated by
            # a strip of blue. Irregular foam breaks up the leading edge.
            if 3<=i<=10:
                a=start+3.94*i/12
                for edge in (i,i+1):
                    v=layer(edge,1)*.58+layer(edge,2)*.42+ring(a,15,-5)
                    if edge==i:begin=v
                yield np.array([begin,v,begin+ring(a+.5,13,23 if i%3 else 9)]),ice
                if i%2:
                    yield from fan(v+ring(a+.4,24,5),ring(a+1.61,38,8),ring(a,6,10),white)
            if 2<=i<=9:
                crest=layer(i,3)
                a=start+3.94*i/12
                yield np.array([layer(i,2),crest,crest+ring(a+1.2,64,39+(i%3)*26)]),white
            if i in (4,6,7,9,11):
                a=start+3.94*i/12
                yield from fan(layer(i,3)+ring(a,53,96+(i%3)*37),ring(a+1.42,29,22),
                               ring(a,16,-9),white if i%2 else aqua)
        for i in range(5):
            a=start+i*.39
            foot=ring(a,453,18)
            yield np.array([foot,foot+ring(a+1.53,64,12),foot+ring(a+.5,119,91+64*(i%2))]),ice if i%2 else white
            yield from fan(ring(a,570,85+34*(i%3)),ring(a+1.6,47,32),ring(a,14,6),ice)

def surge():
    # Broad rising sheets curl outward into two concentric splash crowns.
    # Leave windows between sheets so the head and the front arch stay legible.
    for i in range(9):
        a=i*2*pi/9
        h=448+(i*137)%284
        levels=[(-870,105,.14),(-526,192,.30),(-145,276,.24),
                (165,321,.20),(h-100,392,.14),(h,515,.045)]
        def edge(j,side):
            y,r,width=levels[j]
            return ring(a+.135*j+width*side,r+(i%3)*21,y)
        for j in range(len(levels)-1):
            l,r,u,v=edge(j,-1),edge(j,1),edge(j+1,-1),edge(j+1,1)
            yield from ribbon(l,r,u,v,(blue,water,aqua,ice,white)[j])
            if j in (1,2,3):
                yield np.array([r+.5*(l-r),v,u+ring(a,18,56)]),ice if j<3 else white
        # Separate sheets of spray peel away from the rising column.
        b=a+.83
        for j in range(2):
            theta=b-.3*j
            p=ring(theta,377+h*.09,160+j*101)
            q=ring(theta+.16,540+36*j,h*.65)
            r=ring(theta+.21,609+31*j,h*.58)
            yield np.array([p,q,p+ring(theta+.18,86,-8)]),aqua if j else water
            yield np.array([q,r,p+ring(theta+.18,86,-8)]),white if j else ice
            yield from fan(r+ring(theta,49,42),ring(theta,23,-19),ring(theta+1.57,15,0),white)
        yield from fan(ring(b,549,h+57),ring(b,19,36),ring(b+1.57,18,0),white)
        yield from fan(ring(b+.2,576,h-69),ring(b,13,-24),ring(b+1.57,11,0),ice)
        yield from fan(ring(a+.42,364,38),ring(a+.42,142,276),ring(a+2,42,0),white)
        yield from fan(ring(a+.38,480,380),ring(a+.38,19,42),ring(a+2,15,0),aqua)
        yield from fan(ring(a,182,-625),ring(a,34,271),ring(a+1.57,39,0),ice)

CELLS=16
def cel(age):
    return age if age<12 else 12+(age&3)

def stream(i):
    # Growth in the first twelve frames closes the gap to the lips. After
    # release, the same width of whitewater travels with the pressure front.
    tail=-(32+min(12,i)*56)
    phase=i*pi/2
    length=143-tail
    def v(j,lane):
        u=j/8
        x=tail+length*u
        y=9*sin(phase-5.5*u)+6*cos(7*u+.3*phase)
        r=(.7+.30*min(1,i/5))*(.62+.38*sin(pi*u*.83))*(1 if j<8 else .48)
        wave=17*sin(j*1.98-phase)+9*cos(j*.76+phase)
        # Distinct depths within a section avoid coincident layered faces.
        return [x,y+r*([-141,-86,31,103,149][lane]+wave*(.4 if lane in (1,2) else 1)),1]
    for j in range(8):
        for lane,c in enumerate((blue,water,aqua,ice)):
            yield from ribbon(v(j,lane),v(j,1+lane),v(j+1,lane),v(j+1,1+lane),c)
    # Broken lengthwise foam, a scalloped leading wave and spray thrown free.
    for k in range(7):
        u=(k*.397+i*.068)%1
        x=tail+length*(.17+.65*u)
        y=(k%3-1)*68+24*sin(phase+k)
        yield from fan([x,y,16],[min(length*.22,139),11*sin(k+phase),0],[0,11+k%3*6,0],white if k%3 else ice)
    for side in (-1,1):
        for j in (2,4,6,7):
            x,y,_=v(j,0 if side<0 else 4)
            a=[x-34,y-side*22,18];b=[x+31,y-side*18,18]
            yield np.array([a,b,[x+54,y+side*(29+14*sin(phase+j)),18]]),white
            yield from fan([x+23*sin(phase+j),y+side*(42+17*cos(phase-j)),23],
                           [26+12*sin(j),side*8,0],[0,9,0],white if j%4 else ice)
        yield from fan([118,side*63,12],[53,-side*18,0],[0,43,0],ice)
        yield from fan([111,side*44,22],[71,-side*15,0],[0,17,0],ice)
    yield from fan([158,10*sin(phase),24],[50,0,0],[0,26,0],ice)
def frame(i):
    def point(v):
        return [round(x) for x in v]
    return [[(point(v),(*c,255)) for v in tri] for tri,c in stream(i)]
