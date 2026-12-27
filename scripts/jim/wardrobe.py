"""Rebuild immutable suit displays from the saved texture pages and local palettes."""
import struct
import hashlib
from source import BASE, PKG
from scripts.blitz_humanoid.profile import chain, target, SENTINEL


def pack(profile,main,body,report):
    import json
    colors=json.loads((PKG/'colors.json').read_bytes())
    assert len(colors)==4
    data=bytearray(body)
    fields=chain(body,4)
    # The resident main file owns an external reference to the suit table. No
    # global per-character pointer is needed when P1 and P2 are both at select.
    def block(blob):
        data.extend(bytes(-len(data)%8))
        base=len(data)
        data.extend(blob)
        return base
    def ptr(at,dest):
        fields.append(at)
        struct.pack_into('>H',data,at+2,dest//4)
    joints=[1,2,4,5,6,10,11,12,16,17,19,21,22,24]
    table=block(bytes(16+64*4))
    struct.pack_into('>4sIII',data,table,b'JIM4',4,len(joints),64)
    variants=[]
    atlas=[]
    for costume,(label,hexcolor) in enumerate(colors.items()):
        tint=bytes.fromhex(hexcolor)
        textures={}
        if costume:
            for tex in report['textures']:
                off=tex['offset']
                original=body[off:off+tex['bytes']]
                new=bytearray(original)
                for i,(v,) in enumerate(struct.iter_unpack('>H',original)):
                    r,g,b=[(v>>k)&31 for k in (11,6,1)]
                    if min(r,g,b)>=24 and max(r,g,b)-min(r,g,b)<5:
                        m=round((r+g+b)/3)
                        u,v,w=[round(chan*m/255) for chan in tint]
                        struct.pack_into('>H',new,i*2,(u<<11)|(v<<6)|(w<<1)|1)
                if new!=original:textures[off]=block(new)
        selected={}
        for idx,j in enumerate(joints):
            start=report['display_offsets'][j]
            end=start
            while body[end]!=0xdf:end+=8
            dest=start
            if costume:
                refs=[k for k in range(start,end,8) if body[k] in (1,0xfd)]
                if any(body[k]==0xfd and target(body,k+4) in textures for k in refs):
                    dest=block(body[start:end+8])
                    for k in refs:
                        v=target(body,k+4)
                        ptr(dest+k-start+4,textures.get(v,v))
            selected[j]=dest
            ptr(table+16+64*costume+idx*4,dest)
        variants.append(selected)
        atlas.append(textures)
    assert len(fields)==len(set(fields)) and len(data)<SENTINEL
    for f,nxt in zip(fields,fields[1:]+[SENTINEL]):
        struct.pack_into('>H',data,f,nxt//4)
    assert chain(data,4)==fields
    used=chain(main,0)
    head=bytearray(main)
    attr=len(head)-profile['engine']['attribute_offset']
    assert attr==0x348 and table%4==0
    struct.pack_into('>H',head,used[-1],len(head)//4)
    # File 6 also needs a real reference in the fighter's load closure. Merely
    # declaring its file ID leaves a null weapon attributes pointer in VS.
    head.extend(struct.pack('>4H',len(head)//4+1,table//4,0xffff,0))
    assert chain(head,0)==used+[len(main),len(main)+4]
    req=(BASE/'rules/main_reqlist.txt').read_text()
    (PKG/'main_reqlist.txt').write_text(req.replace('END OF REQ LIST','${CHARACTER}\n${FILE_6}\nEND OF REQ LIST'))
    report.update(character_sha256=hashlib.sha256(data).hexdigest(),main_sha256=hashlib.sha256(head).hexdigest(),
                  model_bytes=len(data),suits=variants,suit_table=table,tinted_pages=atlas)
    offsets=', '.join(hex(0x8e8+(j+4)*4) for j in joints)
    (PKG/'suit_parts.asm').write_text('part_offsets:; dh '+offsets+'\n')
    return bytes(head),bytes(data)
