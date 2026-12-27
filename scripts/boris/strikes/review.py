"""Compare the actual melee display lists, including the special's right palm."""
from pathlib import Path
import sys, re, json, subprocess, struct
import numpy as np
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts')]
from scripts.polish_r51.review import R,mesh,pose,floats,decode_tracks

D=ROOT/'artifacts/boris-strikes'
OLD=ROOT/'artifacts/recovery-r53/workspace/extra_characters/Boris'


def actor(pkg,which,slots):
    data=bytearray((pkg/'character.bin').read_bytes())
    # The draw callback temporarily replaces the two hand display lists.
    offsets=dict(re.findall(r'constant (\w+_DISPLAY)\((0x\w+)\)',(pkg/'melee_data.asm').read_text()+(pkg/'taunt_data.asm').read_text()))
    for j,side in [(6,'LEFT'),(12,'RIGHT')]:
        key=which if side=='RIGHT' or which!='PALM' else 'HAND'
        key='2X' if key=='PALM' else key
        offset=int(offsets[f'{side}_{key}_DISPLAY'],16)
        struct.pack_into('>H',data,15328+44*j+6,offset//4)
    model,_=mesh(bytes(data))
    clips={}
    for s in slots:
        v=decode_tracks((pkg/'animations'/(s+'.bin')).read_bytes(),26)
        frames=np.array([pose(v,t) for t in range(v[0].duration+1)])
        clips[s]=dict(n=len(frames),world=floats(frames))
    return dict(mesh=model,clips=clips)


def sheet(meta,rows,path):
    w,h=meta['width'],meta['height']
    calls=[(i,s,t,a) for i,s,a,ts in rows for t in ts]
    raw=subprocess.check_output(['node',str(R)],input=(json.dumps(meta)+'\n'+json.dumps(calls)).encode())
    n=max(len(ts) for _,_,_,ts in rows)
    page=Image.new('RGB',(n*w,(h+18)*len(rows)),(13,19,27))
    draw=ImageDraw.Draw(page)
    cursor=0
    for row,(i,s,a,ts) in enumerate(rows):
        for col,t in enumerate(ts):
            x,y=col*w,row*(h+18)
            draw.text((x+6,y+2),f'{s}   {t}   {a}°',fill='white')
            frame=Image.frombytes('RGBA',(w,h),raw[cursor:cursor+4*w*h])
            page.paste(frame,(x,y+18))
            cursor+=4*w*h
    page.save(path)


def baseline():
    meta=dict(width=196,height=208,ground=195,scale=.245,actors=[
        actor(OLD,k,['JAB1','DSMASH','FTILT','IDLE']) for k in ('2X','4X','HAND')])
    rows=[(1,'DSMASH',-90,[0,4,8,12,16,19,23,32,47]),(0,'JAB1',-90,[0,2,4,5,7,9,13,17,21]),
          (2,'JAB1',-90,[0,2,4,5,7,9,13,17,21]),(1,'DSMASH',0,[0,4,8,12,16,19,23,32,47])]
    sheet(meta,rows,D/'before.png')


def replay(meta,folder):
    # Three frames take 50 ms in GIF's 10 ms time base, before the final hold.
    w,h=304,292
    view=dict(meta,width=w,height=h,ground=269,scale=.34)
    calls=[(i,'DSMASH',t,-90) for t in range(51) for i in (1,2)]
    raw=subprocess.check_output(['node',str(R)],input=(json.dumps(view)+'\n'+json.dumps(calls)).encode())
    seq=[]
    for t in range(51):
        page=Image.new('RGB',(2*w+2,h+30),(13,19,27))
        for i,name in enumerate(('R53','Boris   /   Strikes '+folder.name[1:].zfill(2))):
            start=(2*t+i)*4*w*h
            x=i*(w+2)
            page.paste(Image.frombytes('RGBA',(w,h),raw[start:start+4*w*h]),(x,30))
            ImageDraw.Draw(page).text((x+w//2,15),name,anchor='mm',fill='#90e5d5' if i else 'white')
        seq.append(page)
    seq[0].save(folder/'sweep.gif',save_all=True,append_images=seq[1:],loop=0,
                duration=[20,10,20]*16+[20,10,320],disposal=2)
    # Review consecutive frames through front impact, transfer, heel and reset.
    sheet(dict(meta,width=142,height=152,ground=138,scale=.17),
          [(2,'DSMASH',-90,list(range(t,min(t+9,51)))) for t in range(0,51,9)],
          folder/'sweep-frames.png')


def review(folder):
    pkg=folder/'Boris'
    moves=json.loads((pkg/'melee.json').read_bytes())
    slots=[m['slot'] for m in moves['moves'] if m['action'].startswith('STRIKE_')]
    meta=dict(width=204,height=220,ground=201,scale=.255,actors=[
        actor(OLD,'2X',[s for s in slots if 'SMASH' not in s]),
        actor(OLD,'4X',[s for s in slots if 'SMASH' in s]),
        actor(pkg,'HAND',slots),actor(pkg,'PALM',['SLAP'])])
    sheet(meta,[(i,'DSMASH',a,[0,5,8,12,16,19,23,30,41]) for a in (-90,0) for i in (1,2)],folder/'sweep.png')
    rows=[]
    for move in [*moves['moves'],moves['slap']]:
        s=move['slot']
        if s not in slots+['SLAP']:continue
        on=move['markers'].get('HIT_1_ON',3)
        off=move['markers'].get('HIT_1_OFF',5)
        n=move['duration']
        ticks=[0,on-2,on,(on+off)//2,off-1,(n+off)//2,n]
        rows.append((3 if s=='SLAP' else 2,s,-90,ticks))
    for i in range(0,len(rows),7):
        sheet(meta,rows[i:i+7],folder/f'poses{i}.png')
    (folder/'motion.json').write_text(json.dumps(meta))
    replay(meta,folder)
    page=Path(__file__).with_name('viewer.html').read_text(encoding='utf8').replace('Strikes 02','Strikes '+folder.name[1:].zfill(2))
    page=page.replace('/* RASTER */',R.read_text()).replace('/* META */',json.dumps(meta))
    page=page.replace('/* MOVES */',json.dumps([m for m in moves['moves'] if m['slot'] in slots]+[moves['slap']]))
    (folder/'index.html').write_text(page,encoding='utf8')
    subprocess.run(['node',Path(__file__).with_name('viewcheck.js'),folder],check=True,timeout=120)


if __name__=='__main__':
    if len(sys.argv)==1:baseline()
    else:review(D/sys.argv[1])
