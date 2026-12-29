"""Pack the open-hand shape and a two-sided, action-only comic callout."""
from struct import pack
from scripts.blitz_humanoid.model import build_model
from scripts.blitz_humanoid.profile import chain, target


def lettering():
    # Seven scanlines per glyph. Thicken the strokes and slant the two rows
    # at the final 64x32 resolution so the letters survive point sampling.
    letters={
        'T':[31,31,4,4,4,4,4], 'H':[17,17,17,31,17,17,17],
        'U':[17,17,17,17,17,17,14], 'N':[17,25,25,21,19,19,17],
        'D':[30,17,17,17,17,17,30], 'E':[31,16,16,30,16,16,31],
        'R':[30,17,17,30,20,18,17], 'C':[15,16,16,16,16,16,15],
        'L':[16,16,16,16,16,16,31], 'A':[14,17,17,31,17,17,17],
        'P':[30,17,17,30,16,16,16], '!':[6,6,6,6,4,0,4]}
    ink={}
    for word,left,top,h,color in [('THUNDER',4,2,11,0xffff),('CLAP!',11,15,14,0xfee1)]:
        for i,ch in enumerate(word):
            for y in range(h):
                for x in range(5):
                    if letters[ch][y*7//h] & (16>>x):
                        for dx in range(2):
                            ink[left+i*(8 if top==2 else 9)+x+dx+(h-y)//5,top+y]=color
    for y in range(13):
        for x in range(3):
            u=7-y//2+x+(3 if y>=6 else 0)
            ink[u,15+y]=ink[u+53,15+y]=0xfc01
    tile={(x+i,y+j):0x1087 for x,y in ink for i in range(-2,3) for j in range(-1,3)}
    tile.update(ink)
    data=b''.join(pack('>H',tile.get((x,y),0)) for y in range(32) for x in range(64))
    return dict(width=64,height=32,rgba16=data,extension='EXTEND',filter='Closest',alpha=True)


def variants(profile,native,model,hands):
    # Both orientations are installed on the same stationary root joint.
    # The second slot here is only a temporary export destination.
    faces=list(hands)
    for joint,side in [(0,1),(3,-1)]:
        for tri in [[(-1,-1),(1,-1),(1,1)],[(-1,-1),(1,1),(-1,1)]]:
            faces.append(dict(joint=joint,color=[255]*4,texture=lettering(),
                vertices=[(0,409+126*y+19*x,side*337*x) for x,y in tri],
                uv=[((x+1)/2,(y+1)/2) for x,y in tri]))
    _,data,info=build_model(profile,native,model,faces)
    return data,info


def attach(append,link,header,info,variant):
    data,alt=variant
    tiles={t['sha256']:t['offset'] for t in info['textures']}
    remap={}
    for tile in alt['textures']:
        old=tile['offset']
        if tile['sha256'] not in tiles:
            new=append(data[old:old+tile['bytes']])
            info['textures'].append(dict(tile,offset=new,alpha=True))
            tiles[tile['sha256']]=new
        remap[old]=tiles[tile['sha256']]
    start=max(t['offset']+t['bytes'] for t in alt['textures'])
    delta=append(data[start:])-start
    for field in chain(data,4):
        if field>=start:
            ptr=target(data,field)
            assert ptr>=start or ptr in remap
            link(field+delta,remap.get(ptr,ptr+delta))
    dl={j:addr+delta for j,addr in alt['display_offsets'].items()}
    # Root, L and R. All offsets are local to this actor's loaded model.
    table=append(bytes(40))
    link(header+28,table)
    normal={0:info['empty_display'],**{j:info['display_offsets'][j] for j in (6,12)}}
    rows=[normal,{0:dl[0],6:dl[6],12:dl[12]},{0:dl[3],6:dl[6],12:dl[12]}]
    for i,row in enumerate(rows):
        for k,addr in enumerate(row.values()):
            link(table+12*i+4*k,addr)
    info['clap']=rows
