"""Install Gyarados's matched resources and fighter-local dispatch."""
from body import *
import shutil,wave
from scripts.blitz_humanoid.profile import chain,target
from scripts.drmundo.signature_data import projectile_bytes
from scripts.blitz.projectile import LAYOUT
from view import actor,raster,Image,ImageDraw
lease()
def save(name,text):
    (PKG/name).write_text(text.strip()+'\n',encoding='utf8')
def resource():
    # Preserve the native ninth guard pointer and the appender's extra file slot.
    b=bytearray((ABI/'main.bin').read_bytes())
    src=(OUT/'base.bin').read_bytes()
    attr=profile['engine']['attribute_offset']
    # The appender currently transposes the names of these two fields.
    # Use native order from Size.adjust_camera_center_point_ and attributes_dump.
    struct.pack_into('>ff',b,attr+0x8c,690.,4050.)
    for row in (*profile['visuals']['model_variants'],*profile['visuals']['electric_skeleton_displays']):
        i=row['field']+2;b[i:i+2]=src[i:i+2]
    g=read(OUT/'guard.json')
    assert g['profile_sha256']==sha(PKG/'profile.json')==read(OUT/'bank.json')['profile_sha256']
    for i,offset in enumerate(g['new_main_guard_pointer_targets']):
        struct.pack_into('>H',b,attr+0x2da+i*4,offset//4)
    for i,box in enumerate(read(ABI/'classic-integration.json')['body_hurtboxes']):
        j=[1,2,8,3,4,7,9,15,17,19,22][i]
        struct.pack_into('>i',b,attr+0x104+i*36,j+4)
        delta,width={1:([0,35,0],[238,288,308]),2:([0,58,0],[236,292,247]),4:([0,-139,109],[168,258,144]),
                     8:([0,-5,133],[290,323,292])}.get(j,([0,0,0],[181,200,196]))
        struct.pack_into('>6f',b,attr+0x110+i*36,*(np.array(delta)@R[j]),*width)
    (PKG/'main.bin').write_bytes(b)
    for name in ['main_reqlist.txt','character_reqlist.txt']:
        shutil.copyfile(ABI/name,PKG/name)
    for name in ['main','character']:
        data=(PKG/(name+'.bin')).read_bytes()
        desc=profile['donor'][name]
        assert len(chain(data,desc['resource_head']))==len((PKG/(name+'_reqlist.txt')).read_text().splitlines())-1
        assert all(target(data,i)<len(data) for i in chain(data,desc['table_head']))
def rage():
    import plasma
    # One loaded file with eight display lists. Rebase the internal vertex
    # pointers and keep the first native projectile header and its map bounds.
    frames=[plasma.frame(i) for i in range(8)]
    payload=bytearray()
    displays=[];links={}
    for tris in frames:
        local=projectile_bytes(dict(triangles=tris))
        shift=len(payload)
        displays.append(target(local,0)+shift)
        for field in chain(local,0):
            if not shift or field:links[field+shift]=target(local,field)+shift
        payload.extend(local)
    offsets=sorted(links)
    for i,field in enumerate(offsets):
        after=offsets[i+1] if i+1<len(offsets) else 0x3fffc
        struct.pack_into('>HH',payload,field,after//4,links[field]//4)
    assert chain(payload,0)==offsets
    assert all(target(payload,k)==v for k,v in links.items())
    # Only the leading front of each pulse contacts terrain.
    struct.pack_into('>hhhh',payload,0x1c,129,0,-129,150)
    save('fire_cells.asm','    OS.align(4)\n    fire_cells:\n    dw '+','.join(map(str,displays)))
    from scripts.drmundo.signature_data import HITBOX
    h=dict(HITBOX,size=382,damage=7,angle=34,element=0,knockback_base=20,knockback_scale=79)
    for i,fields in enumerate(LAYOUT):
        bits=32;word=0
        for name,width in fields:
            bits-=width;word|=h[name]<<bits
        struct.pack_into('>I',payload,0x24+4*i,word)
    (PKG/'rage.bin').write_bytes(payload)
    write(OUT/'spell.json',frames)
def dispatch():
    # Gyarados owns his assembly, including the projectile stack frame and native callbacks.
    # Refresh only the generated hold keyframes between these labels.
    path=PKG/'GyaradosGrabs.asm'
    source=path.read_text()
    first=source.index('    inspection:')
    last=source.index('    scope pull_main_',first)
    table=''.join('    dw '+','.join('0x'+struct.pack('>f',f).hex() for f in row)+'\n' for row in read(OUT/'hold.json'))
    save(path.name,source[:first]+'    inspection:\n'+table+source[last:])
    local=(tip-xyz[8])@R[8]
    path=PKG/'GyaradosSpecials.asm'
    src=path.read_text()
    start=src.index('        li t0, 0x',src.index('scope fire_:'))
    end=src.index('        lw t0, 0x84(a0)',start)
    save(path.name,src[:start]+''.join(f"        li t0, 0x{struct.pack('>f',v).hex()}\n        sw t0, 0x{32+4*i:X}(sp)\n" for i,v in enumerate(local))+src[end:])
from icons import icons
resource();rage();icons();dispatch()
from combat import generate
for name,text in generate(read(PKG/'animation_sources.json')['bindings']):save(name,text)
import costumes
costumes.generate()
