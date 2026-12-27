"""Build one self-contained native WPAttributes and the six supplied laser triangles."""
import struct
import json
from scripts.blitz_humanoid.profile import chain, SENTINEL
from scripts.blitz_humanoid.textures import texture_commands, pack_uv
from scripts.blitz.projectile import LAYOUT
from source import read_obj, PKG

HIT=dict(size=108,angle=20,knockback_scale=22,damage=2,element=0,knockback_weight=0,
    shield_damage=0,attack_count=1,can_setoff=1,sfx=28,priority=1,can_rehit_item=0,
    can_rehit_fighter=0,can_hop=0,can_reflect=1,can_absorb=1,can_shield=1,
    unused_0x2F_b6=0,unused_0x2F_b7=0,knockback_base=8)


def import_ray():
    import bpy
    rows=[r for r in read_obj(True) if r[0]==0]
    assert len(rows)==6
    text=bpy.data.texts.new('Laser triangles')
    text.use_fake_user=True
    text.write(json.dumps([(v,uv) for i,path,v,uv in rows]))
    tex=bpy.data.images.load(str(rows[0][1]))
    tex.name='Jim Laser'
    tex.pack()
    tex.use_fake_user=True


def save_ray():
    import bpy
    rays=json.loads(bpy.data.texts['Laser triangles'].as_string())
    im=bpy.data.images['Jim Laser']
    w,h=im.size
    assert im.packed_file and (w,h)==(16,16)
    pixels=list(im.pixels)
    data=bytearray(64)
    struct.pack_into('>hhhh',data,0x1C,12,0,-12,12)
    for i,fields in enumerate(LAYOUT):
        word=n=0
        for k,bits in fields:
            assert 0<=HIT[k]<1<<bits
            word=word<<bits|HIT[k]
            n+=bits
        struct.pack_into('>I',data,0x24+4*i,word<<(32-n))
    for y in reversed(range(h)):
        for x in range(w):
            i=4*(x+y*w)
            r,g,b=(round(c*31) for c in pixels[i:i+3])
            data.extend(struct.pack('>H',r<<11|g<<6|b<<1|1))
    tex=dict(width=w,height=h,rgba16=bytes(data[64:]),extension='EXTEND',filter='Closest',alpha=False)
    vertices=len(data)
    for vs,uv in rays:
        for (x,y,z),st in zip(vs,uv):
            data.extend(struct.pack('>hhhHhhI',round((z-3.56)*57),round((y-.516)*166),
                                    round(-(x+.189)*108),0,*pack_uv(st,tex),0xffffffff))
    fields={0:len(data)}
    def cmd(a,b=0):
        if a>>24 in (1,0xfd):fields[len(data)+4]=b*4
        data.extend(struct.pack('>II',a,b))
    cmd(0xE7000000)
    cmd(0xD9F1F9FF,5)
    cmd(0xFC121824,0xFF33FFFF)
    for a,b in texture_commands(tex,64):cmd(a,b)
    cmd(0x01012024,vertices//4)
    for i in range(0,36,6):cmd(0x05000000|i<<16|(i+2)<<8|(i+4))
    cmd(0xE7000000)
    cmd(0xD7000000)
    cmd(0xE3001201,0x2000)
    cmd(0xD9FFFFFF,0x00020400)
    cmd(0xDF000000)
    for (p,target),nxt in zip(fields.items(),[*list(fields)[1:],SENTINEL]):
        struct.pack_into('>HH',data,p,nxt//4,target//4)
    assert chain(data,0)==list(fields)
    (PKG/'bolt.bin').write_bytes(data)
    (PKG/'bolt_reqlist.txt').write_text('END OF REQ LIST\n')
