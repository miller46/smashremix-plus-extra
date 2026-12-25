"""Per-actor coat colours. Share packed vertices, never write shared textures in play."""
from body import *
from scripts.blitz_humanoid.profile import chain,target,SENTINEL
COLORS=[(90,179,233),(239,60,66),(92,211,144),(166,96,221)]
JOINTS=[1,2,3,4,7,8,9,10,11,15,16,17,18,19,21,22,23,24]
def dye(rgb,color):
    r,g,b=rgb
    if b>r+30 and g>r+16:
        return tuple(min(255,round(i*b/235)) for i in color)
    return rgb
def generate():
    src=PKG/'character.bin'
    record=read(OUT/'model.json')
    raw=src.read_bytes()[:record['model_bytes']]
    assert sha(OUT/'base.bin')==record['main_sha256']
    if hashlib.sha256(raw).hexdigest()!=record['character_sha256']:
        raw=(OUT/'untinted.bin').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==record['character_sha256']
    (OUT/'untinted.bin').write_bytes(raw)
    out=bytearray(raw)
    fields={p:target(raw,p) for p in chain(raw,4)}
    tables=[[record['display_offsets'][str(i)] for i in JOINTS]]
    for color in COLORS[1:]:
        tiles={}
        displays=[]
        for addr in tables[0]:
            displays.append(len(out))
            for pc in range(addr,len(raw),8):
                op=raw[pc]
                if op==0xfd and fields[pc+4] not in tiles:
                    at=fields[pc+4]
                    info=next(t for t in record['textures'] if t['offset']==at)
                    values=list(struct.iter_unpack('>H',raw[at:at+info['bytes']]))
                    if not any(dye(rgb,color)!=rgb for rgb in (tuple(((v>>n)&31)*255//31 for n in (11,6,1)) for v, in values)):
                        tiles[at]=at
                        continue
                    tiles[at]=len(out)
                    for value, in struct.iter_unpack('>H',raw[at:at+info['bytes']]):
                        rgb=tuple(((value>>n)&31)*255//31 for n in (11,6,1))
                        r,g,b=dye(rgb,color)
                        out.extend(struct.pack('>H',(r>>3)<<11|(g>>3)<<6|(b>>3)<<1|(value&1)))
                if op==0xdf:break
            displays[-1]=len(out)
            for k in range(addr,pc+8,8):
                if k+4 in fields:
                    old=fields[k+4]
                    fields[len(out)+4]=tiles[old] if raw[k]==0xfd else old
                out.extend(raw[k:k+8])
        tables.append(displays)
    import magic
    prop=magic.append(out,fields)
    print("coat sizes",len(raw),len(out))
    assert len(out)<SENTINEL
    links=sorted(fields)
    for i,k in enumerate(links):
        assert k%4==fields[k]%4==0
        struct.pack_into('>HH',out,k,(links[i+1] if i+1<len(fields) else SENTINEL)//4,fields[k]//4)
    assert chain(out,4)==sorted(fields)
    for k,v in fields.items():assert target(out,k)==v
    for name,at in prop.items():assert list(magic.triangles(out,at))==list(magic.local_geometry(name))
    write(OUT/'props.json',prop)
    src.write_bytes(out)
    write(OUT/'coats.json',tables)
    from PIL import Image
    original=Image.open(PKG/'stock_icon_0.png').convert('RGBA')
    for i,color in enumerate(COLORS[1:],1):
        img=original.copy()
        for y in range(img.height):
            for x in range(img.width):
                r,g,b,a=img.getpixel((x,y))
                if a:img.putpixel((x,y),(*dye((r,g,b),color),a))
        img.save(PKG/f'stock_icon_{i}.png')
    source='''scope GyaradosCoats {
    constant BREATH('''+hex(prop['breath'])+''')
    constant SURGE('''+hex(prop['surge'])+''')
    constant BEAM('''+hex(prop['beam'])+''')
    constant EMPTY('''+hex(record['empty_display'])+''')
    OS.align(4)
    offsets:
''' + ''.join('    dw '+','.join(hex(t) for t in row)+'\n' for row in tables)+'''
    scope changed_: {
        lw t0,8(a0)
        lli t1,Character.id.GYARADOS
        bne t0,t1,_finish
        nop
        lw t0,0x14C(a0)
        bnez t0,_air
        lbu t1,0xD(a0)
        sltiu t0,t1,4
        beqz t0,_air
        sll t1,t1,2
        li t0,GyaradosSpecials.stalled
        addu t0,t0,t1
        sw r0,0(t0)
        _air:
        li t0,Character.GYARADOS_file_4_ptr
        lw t0,0(t0)
        beqz t0,_finish
        nop
        // Select a display for this actor only. Any other status, including
        // interruption, restores the original empty accessory display.
        lw t3,4(a0)
        beqz t3,_finish
        nop
        lw t4,0x930(a0)
        beqz t4,_coat
        nop
        lw t5,4(t4)
        bne t5,t3,_coat
        nop
        li t5,BREATH
        addiu t6,a1,-0xE4
        sltiu t6,t6,2
        bnez t6,_set
        nop
        li t5,BEAM
        addiu t6,a1,-0xE6
        sltiu t6,t6,2
        bnez t6,_set
        nop
        li t5,SURGE
        lli t6,0xEB
        beq a1,t6,_set
        lli t6,0xEE
        beq a1,t6,_set
        nop
        li t5,EMPTY
        _set:
        addu t5,t5,t0
        sw t5,0x50(t4)
        _coat:
        lbu t1,0x10(a0)
        sltiu t2,t1,4
        beqz t2,_finish
        nop
        sll t2,t1,6
        sll t1,t1,3
        addu t2,t2,t1
        li t1,offsets
        addu t1,t1,t2
'''
    for i,j in enumerate(JOINTS):
        source+=f'''
        lw t4,{hex(0x8f8+j*4)}(a0)
        beqz t4,_next{i}
        nop
        lw t5,4(t4)
        bne t5,t3,_next{i}
        nop
        lw t5,{4*i}(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next{i}:
'''
    source+='''
        _finish:
        j GyaradosGrabs.on_action_changed_
        nop
    }
}
'''
    (PKG/'GyaradosCoats.asm').write_text(source)
