"""Append immutable jacket display lists to the same model. Keep stock sleeves on every joint."""
import struct,hashlib
from scripts.blitz_humanoid.profile import chain,target,SENTINEL

SUITS={
    'Vienna':'273954 17243e 485974 536e8b',
    'Bordeaux':'92233a 5e112b c95356 ee9d75',
    'Emerald':'17634e 0a3934 379568 77b58a',
    'Ivory':'e5d1a4 917961 fce6bd 73604b'}
PARTS=[1,2,4,5,10,11]

def assemble(profile,main,model,info):
    buf=bytearray(model)
    reloc=chain(buf,4)
    previous=len(reloc)
    def append(raw):
        buf.extend(bytes(-len(buf)%8))
        at=len(buf);buf.extend(raw)
        return at
    header=append(bytes(64+len(SUITS)*32))
    def link(field,value):
        assert value%4==0 and value<SENTINEL
        struct.pack_into('>I',buf,field,value//4)
        reloc.append(field)
    struct.pack_into('>7I',buf,header,0x4d495331,0,1,len(SUITS),len(PARTS),0,32)
    link(header+4,header+64)
    for i,index in enumerate(PARTS):
        struct.pack_into('>H',buf,header+32+i*2,0x8e8+4*profile['joints'][index]['engine_id'])
    variants={}
    for slot,(name,palette) in enumerate(SUITS.items()):
        colors={bytes.fromhex(x):bytes.fromhex(y) for x,y in zip(SUITS['Vienna'].split(),palette.split())}
        displays={}
        for i,index in enumerate(PARTS):
            start=info['display_offsets'].get(index,info['display_offsets'].get(str(index)))
            pos=start
            while model[pos]!=0xdf:pos+=8
            display=start
            if slot:
                display=append(model[start:pos+8])
                for offset in range(start,pos,8):
                    op=model[offset]
                    assert op not in (0xde,0xfd)
                    if op!=1:continue
                    n=(struct.unpack_from('>I',model,offset)[0]>>12)&255
                    base=target(model,offset+4)
                    raw=bytearray(model[base:base+16*n])
                    for j in range(12,len(raw),16):
                        rgb=bytes(raw[j:j+3])
                        if rgb in colors:raw[j:j+3]=colors[rgb]
                    addr=append(raw) if raw!=model[base:base+16*n] else base
                    link(display+offset-start+4,addr)
            link(header+64+32*slot+4*i,display)
            displays[str(index)]=display
        variants[name]=displays
    assert len(buf)<SENTINEL
    for f,g in zip(reloc[previous-1:],reloc[previous:]+[SENTINEL]):
        struct.pack_into('>H',buf,f,g//4)
    assert chain(buf,4)==reloc and len(reloc)==len(set(reloc))
    struct.pack_into('>I',buf,header+20,len(buf)-header)
    m=bytearray(main)
    ext=chain(m,profile['donor']['main']['resource_head'])
    dependency=len(m)
    struct.pack_into('>H',m,ext[-1],dependency//4)
    m.extend(struct.pack('>HH',0xffff,header//4))
    assert chain(m,ext[0])==ext+[dependency]
    info.update(suits=variants,suit_header=header,suit_attr=dependency-profile['engine']['attribute_offset'],
                model_bytes=len(buf),character_sha256=hashlib.sha256(buf).hexdigest(),main_sha256=hashlib.sha256(m).hexdigest())
    return bytes(m),bytes(buf)

def install(pkg,orig,info,lines,emit):
    # Reuse the tested per-actor CharEnvColor hook. No global writes and no held item switch.
    source=orig.parent/'Blitz'
    asm=(source/'BlitzUniforms.asm').read_text()
    asm=asm[asm.index('scope BlitzUniforms'):asm.index('        lw      v0, BlitzUniformData.HELD_OFFSET')]+asm[asm.index('        lli     t5, BlitzUniformData.JOINT_COUNT'):]
    asm=asm[:asm.index('        lli     at, BlitzModelData.HAND_STRUCT_OFFSET')]+asm[asm.index('        _install:'):]
    asm=asm.replace('Blitz','Mises').replace('BLITZ','MISES').replace('424C5531','4D495331').replace('Bears','Vienna')
    constants=f"""scope MisesUniformData {{
    constant ATTRIBUTES_DEPENDENCY(0x{info['suit_attr']:X})
    constant COSTUME_COUNT(4)
    constant JOINT_COUNT({len(PARTS)})
    constant COSTUME_SHIFT(5)
}}
"""
    emit(pkg/'suits.asm',constants+asm)
    hook=next((source/'additions').glob('*uniform*.yaml')).read_text()
    emit(pkg/'additions/suits.yaml',hook.replace('BLITZ','MISES').replace('Blitz','Mises').replace('blitz','mises'))
    req=(orig/'main_reqlist.txt').read_text().replace('END OF REQ LIST','${CHARACTER}\nEND OF REQ LIST')
    emit(pkg/'main_reqlist.txt',req)
    lines+=['include "./suits.asm"','Character.set_default_costumes(Character.id.MISES, 0, 1, 2, 3, 1, 0, 2)',
            'Teams.add_team_costume(YELLOW, MISES, 3)',
            'Character.set_costume_shield_colors(MISES, BLUE, RED, GREEN, WHITE, BLUE, RED, GREEN, WHITE)']
