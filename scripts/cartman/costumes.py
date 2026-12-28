"""Use the supplied team jackets and angry and open mouth textures per fighter."""
import hashlib
import struct
from scripts.blitz_humanoid.profile import SENTINEL, chain, target

PARTS=(2,6,12,8)
COLORS={'Red':(193,24,41),'Blue':(13,66,150),'Green':(11,135,64),'Yellow':(255,247,48)}


def packed(key):
    import bpy
    image=bpy.data.images[key+'.png']
    pixels=list(image.pixels)
    w,h=image.size
    result=bytearray()
    for y in reversed(range(h)):
        for x in range(w):
            start=4*(w*y+x)
            r,g,b=[round(v*255)>>3 for v in pixels[start:start+3]]
            result.extend(struct.pack('>H',r<<11|g<<6|b<<1|1))
    return bytes(result)


def assemble(profile,main,model,info):
    buf=bytearray(model)
    reloc=chain(buf,4)
    before=len(reloc)
    def append(raw):
        buf.extend(bytes(-len(buf)%8))
        at=len(buf)
        buf.extend(raw)
        return at
    def link(field,value):
        assert value%4==0 and value<SENTINEL
        struct.pack_into('>I',buf,field,value//4)
        reloc.append(field)
    from expressions import FACES, OFFSET, table
    assert OFFSET==0xe8
    header=append(bytes(OFFSET)+table())
    struct.pack_into('>7I',buf,header,0x43544D31,0,1,len(COLORS),len(PARTS),0,32)
    link(header+4,header+64)
    for i,j in enumerate(PARTS):
        struct.pack_into('>H',buf,header+32+i*2,0x8e8+4*profile['joints'][j]['engine_id'])
    def find(key):
        digest=hashlib.sha256(packed(key)).hexdigest()
        return next(t['offset'] for t in info['textures'] if t['sha256']==digest)
    def clone(j,tiles):
        start=info['display_offsets'][j]
        end=start
        while model[end]!=0xdf:
            end+=8
        display=append(model[start:end+8])
        for p in range(start,end,8):
            if model[p] in (1,0xfd):
                ptr=target(model,p+4)
                link(display+p-start+4,tiles.get(ptr,ptr))
        return display
    variants={}
    for slot,name in enumerate(COLORS):
        tiles={find('body'):append(packed('body_'+name.lower()))} if slot else {}
        displays={}
        for i,j in enumerate(PARTS):
            display=clone(j,tiles) if slot and j!=8 else info['display_offsets'][j]
            link(header+64+slot*32+4*i,display)
            displays[j]=display
        variants[name]=dict(displays=displays,tiles=tiles)
    # Props are invisible in the default descriptors, including inherited reactions.
    empty=info['empty_display']
    for i,j in enumerate((4,10,5)):
        link(header+192+i*4,info['display_offsets'][j])
        for lod in ('high_offset','low_offset'):
            field=profile['descriptor'][lod]+44*j+4
            assert field in reloc
            struct.pack_into('>H',buf,field+2,empty//4)
    link(header+204,empty)
    expressions={}
    shared={}
    for i,(name,(_,keys)) in enumerate(FACES.items()):
        for repl in keys.values():
            if repl not in shared: shared[repl]=append(packed(repl))
        tiles={find(key):shared[repl] for key,repl in keys.items()}
        face=clone(8,tiles)
        link(header+208+4*i,face)
        expressions[name]=dict(displays={8:face},tiles=tiles)
    info['faces']=expressions
    assert len(buf)<SENTINEL
    for a,b in zip(reloc[before-1:],reloc[before:]+[SENTINEL]):
        struct.pack_into('>H',buf,a,b//4)
    assert chain(buf,4)==reloc and len(reloc)==len(set(reloc))
    struct.pack_into('>I',buf,header+20,len(buf)-header)
    m=bytearray(main)
    ext=chain(m,profile['donor']['main']['resource_head'])
    dependency=len(m)
    struct.pack_into('>H',m,ext[-1],dependency//4)
    m.extend(struct.pack('>HH',0xffff,header//4))
    assert chain(m,ext[0])==ext+[dependency]
    info.update(costumes=variants,header=header,attribute=dependency-profile['engine']['attribute_offset'],
                model_bytes=len(buf),character_sha256=hashlib.sha256(buf).hexdigest(),main_sha256=hashlib.sha256(m).hexdigest())
    return bytes(m),bytes(buf)


def install(out):
    from source import BASE, PKG
    import yaml
    import json
    info=json.loads((out/'model.json').read_bytes())
    import shutil
    from pathlib import Path
    assert info['attribute']==0x348
    for f in ('suits.asm','additions/suits.yaml'):
        shutil.copyfile(Path(__file__).parent/f,PKG/f)
    req=(BASE/'rules/main_reqlist.txt').read_text()
    (PKG/'main_reqlist.txt').write_text(req.replace('END OF REQ LIST','${CHARACTER}\nEND OF REQ LIST'),newline='\n')
    cfg=yaml.safe_load((PKG/'config.yaml').read_text())
    cfg['num_costumes']=4
    (PKG/'config.yaml').write_text(yaml.safe_dump(cfg,sort_keys=False),newline='\n')
    with (PKG/'main.asm').open('a',newline='\n') as f:
        f.write('include "./suits.asm"\nCharacter.set_default_costumes(Character.id.CARTMAN, 0, 1, 2, 3, 0, 1, 2)\n'
                'Teams.add_team_costume(YELLOW, CARTMAN, 3)\n'
                'Character.set_costume_shield_colors(CARTMAN, RED, BLUE, GREEN, YELLOW, RED, BLUE, GREEN, YELLOW)\n')
