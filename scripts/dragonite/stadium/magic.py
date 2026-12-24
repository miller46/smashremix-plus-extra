"""Render a white-hot core, orange sheath and rings on the mouth socket."""
from body import *
from scripts.blitz_humanoid.model import command,packed_vertex_batches
from scripts.blitz_humanoid.profile import target

def triangle(a,b,c,color):
    return np.array([a,b,c]),tuple(color)

def quad(a,b,c,d,col):
    yield triangle(a,b,c,col)
    yield triangle(a,c,d,col)


def beam():
    def ring(z,r,a):return [r*cos(a),r*sin(a),z]
    for z1,z2,r1,r2,col in [
        (-36,100,45,160,(255,154,25)),(100,265,160,94,(255,231,65)),
        (265,1980,94,102,(255,210,60)),(1980,2150,102,0,(255,143,36))]:
        for i in range(10):
            a=i*pi/5;b=a+pi/5
            color=(255,255,232) if i%5 in (0,4) else col
            yield from quad(ring(z1,r1,a),ring(z1,r1,b),ring(z2,r2,b),ring(z2,r2,a),color)
    for z in (203,684,1338,1891):
        for i in range(10):
            a=i*pi/5;b=a+pi/5
            yield from quad(ring(z,167,a),ring(z,167,b),ring(z+37,129,b),ring(z+37,129,a),(255,111,36))
def breath():
    # A blue core with alternating, swept flame tips. It winds around the
    # muzzle axis, then shrinks as the free projectile leaves the flame.
    def ring(z,r,a):return [r*cos(a),r*sin(a),z]
    for i in range(12):
        a=i*pi/6;b=a+pi/6
        c=[(49,126,255),(121,243,255),(237,254,255),(42,190,255)][i%4]
        yield from quad(ring(-28,41,a),ring(-28,41,b),ring(138,109,b+.3),ring(138,109,a+.3),c)
        yield from quad(ring(138,109,a+.3),ring(138,109,b+.3),ring(292,88,b+.64),ring(292,88,a+.64),c)
        yield triangle(ring(292,88,a+.64),ring(292,88,b+.64),ring(430+(i%3)*74,42,b+.88),c)
        if not i%2:
            yield triangle(ring(90,87,a),ring(166,103,b),ring(270,162,a+.47),(28,111,255))
MODELS={'beam':beam,'breath':breath}
def local_geometry(name):
    for v,col in MODELS[name]():
        pts=np.rint(v@R[14]).astype(int)
        if np.cross(pts[1]-pts[0],pts[2]-pts[0]).any():
            yield pts.tolist(),col

def append(data,links):
    # The action hook selects this actor-local display. It is never a
    # default display, so menu loads and native reactions start prop-free.
    info={}
    for name in MODELS:
        data.extend(bytes(-len(data)%8))
        packed=[tuple(struct.pack('>hhhHhhBBBB',*v,0,0,0,*rgb,255) for v in face)
                for face,rgb in local_geometry(name)]
        pieces=[]
        for vertices,indices in packed_vertex_batches(packed):
            pieces.append((len(data),len(vertices),indices))
            data.extend(b''.join(vertices))
        info[name]=len(data)
        data.extend(command(0xe7000000)+command(0xd7000000)+command(0xd9fdffff,5)+command(0xfcffffff,0xfffe793c))
        for at,n,tris in pieces:
            links[len(data)+4]=at
            data.extend(command(0x01000000 | n<<12 | n<<1))
            for a,b,c in tris:data.extend(bytes((5,2*a,2*b,2*c,0,0,0,0)))
        data.extend(command(0xe7000000)+command(0xd9ffffff,0x20000)+command(0xdf000000))
    return info

def triangles(data,at):
    # Re-read the exact packed vertices and colors for the offline player.
    pos=at
    while pos<len(data):
        op=data[pos]
        if op==0xdf:return
        if op==1:
            ptr=target(data,pos+4)
            count=(int.from_bytes(data[pos:pos+4],'big')>>12)&255
            verts=[struct.unpack_from('>hhh6xBBB',data,ptr+16*i) for i in range(count)]
        if op==5:
            tri=[verts[i//2] for i in data[pos+1:pos+4]]
            yield [list(v[:3]) for v in tri],tri[0][3:]
        pos+=8
    raise ValueError('Unterminated prop display')
