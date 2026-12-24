"""Original rigid broom and spell circle for the otherwise empty accessory joint."""
from body import *
from scripts.blitz_humanoid.model import command,packed_vertex_batches
from scripts.blitz_humanoid.profile import target

def triangle(a,b,c,color):
    return np.array([a,b,c]),tuple(color)

def quad(a,b,c,d,col):
    yield triangle(a,b,c,col)
    yield triangle(a,c,d,col)

def tube(rings,colors,count=8):
    # The sweep is along +Z, with lit facets across the straw and handle.
    def point(row,i):
        z,y,r=row
        return [r*cos(2*pi*i/count),y+r*sin(2*pi*i/count),z]
    for a,b in zip(rings,rings[1:]):
        for i in range(count):
            yield from quad(point(a,i),point(a,i+1),point(b,i+1),point(b,i),colors[i%len(colors)])
    for row in [rings[0],rings[-1]]:
        for i in range(count):
            yield triangle([0,row[1],row[0]],point(row,i),point(row,i+1),colors[0])

def star(z,y,r,col,x=-38):
    # Pinched four-point glint with a bright core.
    for k in range(4):
        a=k*pi/2
        p=lambda side,h:[x-3*h,y+sin(a+side)*r*h,z+cos(a+side)*r*h]
        yield triangle(p(-pi/4,.29),p(0,1),p(pi/4,.29),col)
    yield from quad([x-5,y-r*.27,z],[x-5,y,z+r*.27],[x-5,y+r*.27,z],[x-5,y,z-r*.27],(255,255,251))

def broom():
    wood=[(199,101,45),(247,164,76),(255,191,97),(221,129,55),(168,78,42),(92,36,32),(104,44,35),(147,60,37)]
    straw=[(251,179,57),(255,219,96),(254,205,73),(222,142,38),(252,183,60),(193,99,31),(146,68,36),(202,114,32)]
    brass=[(255,186,39),(255,242,141),(255,224,89),(250,175,46),(251,190,53),(184,86,24),(204,116,25),(253,156,25)]
    red=[(246,63,58),(255,101,74),(244,51,62),(225,49,52),(185,23,51),(137,20,59),(155,26,36),(214,41,55)]
    yield from tube([(-317,-7,17),(197,6,16),(339,25,16),(378,40,21),(390,44,12)],wood)
    yield from tube([(-472,-36,69),(-391,-16,80),(-291,0,36),(-250,-2,21)],straw)
    # Separate uneven reed bundles turn the end into a brush, even in silhouette.
    for i in range(8):
        a=2*pi*i/8
        b=a+pi/4
        def q(t,r):return [r*cos(t),-22+r*sin(t),-412]
        end=[77*cos(a+.32),-48+90*sin(a+.32),-524+(i%3)*26]
        yield triangle(q(a,72),end,q(b,72),straw[i])
        yield triangle(q(a,72),[0,-25,-432],end,straw[(i+1)%8])
        yield triangle(q(b,72),end,[0,-25,-432],straw[(i+2)%8])
    yield from tube([(-327,-6,54),(-273,0,35)],red)
    for z,y,r in [(-327,-6,55),(-279,0,40),(316,23,20),(358,32,21)]:
        yield from tube([(z-6,y,r),(z+6,y,r)],brass)
    for z,y,r,col in [(-506,60,29,(103,248,255)),(-572,-63,26,(255,218,60)),(-407,-119,17,(255,93,170))]:
        yield from star(z,y,r,col)

def sigil():
    cyan=(63,241,255);gold=(255,222,60);pink=(255,82,156)
    # Leave space for Kamek in the middle, and for the hit sparks at both sides.
    for i in range(6):
        a=i*pi/3
        color=[pink,gold,cyan][i%3]
        for n in range(4):
            p=lambda theta,r:[-128,r*sin(theta),r*cos(theta)]
            t=a+.21+n*.157
            yield from quad(p(t,279),p(t+.158,279),p(t+.158,289),p(t,289),color)
        y,z=284*sin(a),284*cos(a)
        sides=(3,4,10)[i%3]
        for j in range(sides):
            def point(k,r):
                t=a+2*pi*k/sides+(.785 if sides==4 else 0)
                return [-158,y+r*sin(t),z+r*cos(t)]
            yield from quad(point(j,58),point(j+1,58),point(j+1,34),point(j,34),color)
            yield from quad(point(j,34),point(j+1,34),point(j+1,28),point(j,28),(255,254,223))
        yield from star(341*cos(a+.51),341*sin(a+.51),32,[cyan,pink,gold][i%3],-146)

MODELS={'broom':broom,'sigil':sigil}
def local_geometry(name):
    for v,col in MODELS[name]():
        pts=np.rint(v@R[14]).astype(int)
        if np.cross(pts[1]-pts[0],pts[2]-pts[0]).any():
            yield pts.tolist(),col

def append(data,links):
    # Both lists are actor-local choices at the accessory slot. Neither is a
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
