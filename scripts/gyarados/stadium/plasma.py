"""Fighter-local crests, whirlpool, and eight expanding Hydro Pump displays."""
from body import *
white=(230,255,255);ice=(118,245,255);water=(26,171,245);blue=(37,98,220)
def fan(center,u,v,color):
    a,b,c=np.asarray(center),np.asarray(u),np.asarray(v)
    yield np.array([a-b*.7,a+c,a+b]),color
    yield np.array([a+b,a-c,a-b*.7]),color

def jet():
    for i in range(9):
        a=i*2*pi/9;x,y=cos(a),sin(a)
        yield from fan([75*x,75*y,59],[x*54,y*54,91],[-27*y,27*x,0],white if i%2 else ice)
        yield from fan([140*x,140*y,130],[16*x,16*y,27],[-10*y,10*x,0],white)
def spiral():
    for k in range(3):
        def pt(i,edge):
            a=k*2*pi/3+i*.28
            r=180+40*i-60*edge
            return [r*cos(a),-107+13*i+edge*51,r*sin(a)]
        for i in range(10):
            a,b,c,d=pt(i,0),pt(i,1),pt(i+1,1),pt(i+1,0)
            yield np.array([a,b,d]),blue if i<4 else water
            yield np.array([b,c,d]),ice if i<8 else white
            if i>5:
                yield np.array([b,c,np.array(c)+[0,(i%3+1)*48,0]]),white
        a=k*2*pi/3+2.94
        yield from fan([560*cos(a),138,560*sin(a)],[29,54,-32],[-19,0,-18],ice)
def surge():
    for i in range(9):
        a=i*2*pi/9;x,y=cos(a),sin(a)
        l=520+145*(i%3)
        yield from fan([153*x,-55,153*y],[63*x,l,63*y],[-94*y,0,94*x],water if i%2 else ice)
        yield from fan([221*x,61,221*y],[98*x,l*.64,98*y],[-54*y,0,54*x],white)
        yield from fan([256*x,l*.76,256*y],[13*x,54,13*y],[-23*y,0,23*x],ice)
def cel(age):return age//2 if age<8 else 4+(age//2)%4
def stream(i):
    for k,c in enumerate([blue,water,ice,white]):
        r=[134,119,82,37][k];z=4+9*k
        def v(j,side):
            a=(j+i)*1.56
            x=[-402,-237,-93,0,98,148][j]
            y=21*sin(a)+side*r*(.84+.15*cos(a*side))*(.25 if j==5 else .5 if j==0 else 1)
            return [x,y,z]
        for j in range(5):
            a,b,c1,d=v(j,-1),v(j,1),v(j+1,1),v(j+1,-1)
            yield [a,b,c1],c
            yield [a,c1,d],c
    for k in range(12):
        a=k*2*pi/12+.4*i
        yield from fan([-54+211*cos(a),147*sin(a),38],[29+12*(k%3),-12*sin(a),0],[0,9+k%3*3,0],white if k%3 else ice)
def frame(i):
    extension=[.045,.28,.53,.8,1,1,1,1][i]
    def point(v):
        x,y,z=v
        return [round(x*(extension if x<0 else 1)),round(y*(.67+.33*extension)),round(z)]
    return [[(point(v),(*c,255)) for v in tri] for tri,c in stream(i%4)]
