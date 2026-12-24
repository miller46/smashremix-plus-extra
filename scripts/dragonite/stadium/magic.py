"""Dragonite mouth effects packed into fighter-local displays."""
from body import *
from scripts.blitz_humanoid.model import command,packed_vertex_batches
from scripts.blitz_humanoid.profile import target

from plasma import body_fx,laser,jet
def beam():return body_fx(laser)
def breath():return body_fx(jet)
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
        data.extend(command(0xe7000000)+command(0xd7000000)+command(0xd9fdf9ff,5)+command(0xfcffffff,0xfffe793c))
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
