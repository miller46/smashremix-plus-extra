"""Four actor-local sets of torn shorts. Immutable displays share the original vertices."""
import hashlib
import struct
from scripts.blitz_humanoid.profile import SENTINEL, chain, target

PARTS=(1,16,17,21,22)
COLORS={'Charcoal':None,'Crimson':(255,48,38),'Cobalt':(52,131,255),'Gold':(255,190,29)}


def color(pixel,tint):
    if not tint:
        return pixel
    r,g,b=[(pixel>>q)&31 for q in (11,6,1)]
    if g>r+1 and g>b:
        return pixel
    lum=min(1.06,(r+g+b)/43)
    red,green,blue=[min(31,round(v*lum/8)) for v in tint]
    return (red<<11)|(green<<6)|(blue<<1)|1


def assemble(profile,main,model,info,variants_data):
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
    header=append(bytes(64+len(COLORS)*32))
    struct.pack_into('>7I',buf,header,0x484C4B31,0,1,len(COLORS),len(PARTS),0,32)
    link(header+4,header+64)
    for i,j in enumerate(PARTS):
        struct.pack_into('>H',buf,header+32+i*2,0x8e8+4*profile['joints'][j]['engine_id'])
    variants={}
    for slot,(name,tint) in enumerate(COLORS.items()):
        displays={}
        tiles={}
        # All thigh polygons use the same shorts island. Leave the other
        # small UV islands and green calf pixels alone.
        leg=info['display_offsets'][16]
        texture=next(target(model,p+4) for p in range(leg,len(model),8) if model[p]==0xfd)
        size=next(t['bytes'] for t in info['textures'] if t['offset']==texture)
        if slot:
            original=model[texture:texture+size]
            tiles[texture]=append(b''.join(struct.pack('>H',color(c,tint))
                                   for c, in struct.iter_unpack('>H',original)))
        for i,j in enumerate(PARTS):
            start=info['display_offsets'][j]
            end=start
            while model[end]!=0xdf:
                end+=8
            display=start
            if slot:
                display=append(model[start:end+8])
                for p in range(start,end,8):
                    if model[p] in (1,0xfd):
                        ptr=target(model,p+4)
                        link(display+p-start+4,tiles.get(ptr,ptr))
            link(header+64+slot*32+4*i,display)
            displays[j]=display
        variants[name]=dict(displays=displays,tiles=tiles)
    import clap
    assert [profile['joints'][j]['engine_id'] for j in (0,6,12)]==[4,10,16]
    clap.attach(append,link,header,info,variants_data)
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
    from source import BASE, PKG, ROOT
    import yaml
    import json
    info=json.loads((out/'model.json').read_bytes())
    src=PKG.parent/'_MisesSeminar/Mises'
    for rel in ('suits.asm','additions/suits.yaml'):
        file=(src/rel).read_text()
        file=file.replace('MISES','HULK').replace('Mises','Hulk').replace('mises','hulk')
        file=file.replace('4D495331','484C4B31').replace('Vienna','Charcoal')
        file=file.replace('JOINT_COUNT(6)',f'JOINT_COUNT({len(PARTS)})')
        if rel=='suits.asm':
            before='        addiu   t4, t0, 0x0020'
            assert file.count(before)==1
            file=file.replace(before,'        lw      t9, 0x001C(t0)              // Thunderclap table\n'+before)
            marker='        _return:\n        jr      ra'
            assert file.count(marker)==1
            file=file.replace(marker,(ROOT/'scripts/hulk/palms.asm').read_text().rstrip()+'\n'+marker,1)
        assert info['attribute']==0x348
        (PKG/rel).write_text(file,newline='\n')
    req=(BASE/'rules/main_reqlist.txt').read_text()
    (PKG/'main_reqlist.txt').write_text(req.replace('END OF REQ LIST','${CHARACTER}\nEND OF REQ LIST'),newline='\n')
    cfg=yaml.safe_load((PKG/'config.yaml').read_text())
    cfg['num_costumes']=4
    (PKG/'config.yaml').write_text(yaml.safe_dump(cfg,sort_keys=False),newline='\n')
    with (PKG/'main.asm').open('a',newline='\n') as f:
        f.write('include "./suits.asm"\nCharacter.set_default_costumes(Character.id.HULK, 0, 1, 2, 3, 1, 2, 0)\n'
                'Teams.add_team_costume(YELLOW, HULK, 3)\n'
                'Character.set_costume_shield_colors(HULK, GREEN, RED, BLUE, YELLOW, GREEN, RED, BLUE, YELLOW)\n')
