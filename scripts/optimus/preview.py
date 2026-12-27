"""Decode the installed rigid displays and FigaTrees, including mixed hidden parents."""
from pathlib import Path
import sys,json,base64
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human')]
from review import display_triangles,render,encode,floats,bind,motion,read,RASTER
OUT=ROOT/'artifacts/optimus'

def mesh(path,mode):
    model=(path/'character.bin').read_bytes()
    info=read(path/'displays.json')
    displays=info['displays']
    rows={} if mode.startswith('Truck') else dict(displays['Robot'])
    if mode in ('Approval','Energon'): rows['12']=displays[mode]['12']
    else: rows.update(displays[mode])
    verts,ids,corners=[],{},[]
    for key,addr in rows.items():
        for f in display_triangles(model,addr):
            for v in f:
                k=(int(key),*v[:3])
                if k not in ids:
                    ids[k]=len(verts)
                    verts.append(k)
                corners.extend((ids[k],0,0,*v[6:9]))
    return dict(verts=floats(verts),corners=floats(corners),material=encode(bytes(len(corners)//18)),
        atlas=[dict(w=1,h=1,rgb=encode(b'\xff'*3))],scale=1)

def form(slot,t):
    if slot in ('DRIVE','RAM','CAB') or (slot=='FOLD' and t>=11) or (slot=='UNFOLD' and t<6):return 1
    if slot=='TAUNT' and 10<=t<50:return 2
    if slot=='AXE' and 5<=t<28:return 3
    if slot=='BOOST' and 7<=t<23:return 5 if 10<=t<19 else 4
    return 0

def data(out):
    path=out/'fighters/Optimus'
    clips={'REST':dict(world=floats(bind()),n=1)}
    cab=bind()
    cab[0,1,1,3]=200
    clips['CAB']=dict(world=floats(cab),n=1)
    for slot,entry in read(path/'animation_sources.json').items():
        poses=motion(out,'Optimus',slot,entry)
        clips[slot]=dict(n=len(poses),world=floats(poses),loop=entry['loop'])
    modes=['Robot','Truck','Approval','Energon']
    if 'Jets' in read(path/'displays.json')['displays']:modes.extend(['Ignition','Jets'])
    return [dict(mesh=mesh(path,k),clips={s:e for s,e in clips.items() if any(form(s,t)==i for t in range(e['n']))})
            for i,k in enumerate(modes)]

def frames(actors,rows,w,h,scale,ground,studio=True):
    selected=sorted(set(form(s,t) for s,t,a in rows))
    ids={k:i for i,k in enumerate(selected)}
    sub=[dict(mesh=actors[k]['mesh'],clips={s:actors[k]['clips'][s] for s,t,a in rows if form(s,t)==k}) for k in selected]
    return render(dict(width=w,height=h,scale=scale,ground=ground,actors=sub,studio=studio),
                  [(ids[form(s,t)],s,t,a) for s,t,a in rows])

def sheet(actors,out,rows,name,n=4,w=272,h=290,scale=.35):
    pics=frames(actors,rows,w,h,scale,h-20)
    grid=Image.new('RGB',(w*n,h*((len(rows)+n-1)//n)))
    for i,pic in enumerate(pics):
        ImageDraw.Draw(pic).text((6,6),str(rows[i]),fill='white')
        grid.paste(pic,(i%n*w,i//n*h))
    grid.save(out/(name+'.png'))

def art(actors,path):
    im=frames(actors,[('REST',0,-21)],620,800,1,750,False)[0]
    px=np.array(im)
    mask=(px[:,:,2].astype(int)-px[:,:,0]==22)&(px[:,:,1].astype(int)-px[:,:,0]==9)
    px[mask,3]=0
    cut=Image.fromarray(px).crop((202,42,418,258))
    cut.resize((32,32),Image.Resampling.LANCZOS).save(path/'portrait.png')
    from PIL import ImageEnhance
    flash=ImageEnhance.Brightness(cut.resize((32,32),Image.Resampling.LANCZOS)).enhance(1.55)
    flash.save(path/'portrait_flash.png')
    hud=Image.new('RGBA',(30,20))
    hud.paste(cut.resize((20,20),Image.Resampling.LANCZOS),(5,0))
    hud.save(path/'hud.png')
    # At 8 x 10 only the crown, eyes and mask survive. Mark team by the shoulders.
    rows=['b......b','b..ll..b','bbbllbbb','lblbblbl','bd....db',
          'bdccccdb','bsswwssb','.sswwss.','rrssssrr','rrr..rrr']


    for index,team in enumerate(('f21b31','2684ff','36d887','e7eeff')):
        palette=dict(b='1744af',l='548aff',d='0d244a',c='5cf6ff',s='94b5e0',w='ffffff',r=team)
        icon=Image.new('RGBA',(8,10))
        icon.putdata([tuple(bytes.fromhex(palette[v]))+(255,) if v!='.' else (0,0,0,0) for row in rows for v in row])
        icon.save(path/f'stock_icon_{index}.png')
def review(out):
    actors=data(out)
    sheet(actors,out,[('REST',0,0),('REST',0,-90),('CAB',0,0),('CAB',0,-90),
        ('MENU_WAIT',0,-10),('IDLE',0,-90),('WALK_FAST',14,-90),('CROUCH_IDLE',0,-90)],'fit')
    art(actors,out/'fighters/Optimus')
    return actors

if __name__=='__main__':review(OUT/sys.argv[1])
