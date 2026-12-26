"""Side-by-side joint and contact study of the revised strike paths on the shipped rig."""
from pathlib import Path
import sys,json,math,os
from PIL import Image,ImageDraw
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts')]
from strikes import plan,PEOPLE
from scripts.contact_r49.pose import world,decode_tracks,PARENT
D=ROOT/'artifacts/contact-r52-cpu'


def frames(name):
    clips={}
    for key,(root,on,off,height) in plan(name).items():
        case=[]
        for version,base in enumerate([D.parent/'polish-r51',D]):
            data=(base/'workspace/extra_characters'/name/'animations'/(key+'.bin')).read_bytes()
            tracks=decode_tracks(data,26)
            scale=json.loads((base/'Dragonite/roster.json').read_bytes())[name.upper()]['scale']
            rows=[]
            for t in range(tracks[0].duration+1):
                w=world(tracks,t)
                row=[(w[i][:3,3]*scale).round(2).tolist() for i in range(4,29)]
                rows.append(row)
            case.append(np.array(rows))
        assert case[0].shape==case[1].shape
        assert np.allclose(case[0][[0,-1]],case[1][[0,-1]])
        clips[key]=dict(on=on,off=off,samples=np.array(case).tolist())
    return clips


def picture(draw,x,y,pts,hits):
    def xy(p):
        return (x+58+p[2]*.137,y+153-p[1]*.137)
    draw.line((x,y+153,x+141,y+153),fill='#536480')
    for i,parent in enumerate(PARENT[:25]):
        if parent is None or i+4 in (17,18):continue
        color='#acbace' if i+4 not in (8,9,10,19,20,21,22,23) else '#7ee6db'
        draw.line([xy(pts[i]),xy(pts[parent-4])],fill=color,width=3)
    a,b=xy(pts[8])
    draw.ellipse((a-9,b-11,a+9,b+5),fill='#c9d2e3')
    for t,x1,y1,z,r,*_ in hits:
        a,b=xy([x1,y1,z])
        r=r*.137
        draw.ellipse((a-r,b-r,a+r,b+r),fill='#ffa03451',outline='#ffad56')


def sheets():
    scans=[json.loads((D/k/'scan.json').read_bytes())['moves'] for k in ('r51','r52')]
    motions={}
    for name in (*PEOPLE,'Mises','Zangief','Blitz'):
        clips=frames(name)
        motions[name]=clips
        im=Image.new('RGB',(990,178*len(clips)+40),'#101a28')
        draw=ImageDraw.Draw(im,'RGBA')
        draw.text((18,13),name+'      R51  /  R52          Orange circles mark attack centers and radii. Projection omits depth.',fill='white')
        for i,(key,row) in enumerate(clips.items()):
            mv=key.lower().replace('_','').replace('tilt','t').replace('smash','s').replace('ftlow','ftL')
            on,off=row['on'],row['off']
            y=40+i*178
            draw.text((10,y+65),key,fill='#8eede6')
            for j,(version,t) in enumerate(((0,on),(1,on-2),(1,on),(1,on+1),(1,off),(1,off+4))):
                x=96+j*149
                vol=scans[version][name.upper()][mv]['volumes']
                picture(draw,x,y,row['samples'][version][t],[hit for hit in vol if hit[0]==t])
                draw.text((x+8,y+3),f'R{51+version}     {t}',fill='#afbcd4')
        im.save(D/(name+'.png'))
    (D/'strike-motion.json').write_text(json.dumps(motions))


def tongue():
    import subprocess
    sys.path.insert(0,str(ROOT/'scripts/polish_r51'))
    from review import R,gengar_mesh,floats
    from scripts.gengar_figatree_runtime import simulate
    actor=D/'workspace/extra_characters/Gengar'
    d=(actor/'character.bin').read_bytes()
    seq=(actor/'animations/ATTACK_AIR_F.bin').read_bytes()
    prior=D.parent/'polish-r51/workspace/extra_characters/Gengar'
    assert seq==(prior/'animations/ATTACK_AIR_F.bin').read_bytes()
    assert d==(prior/'character.bin').read_bytes()
    joints,model=gengar_mesh(d,tongue=True)
    model['scale']=json.loads((D/'Dragonite/roster.json').read_bytes())['GENGAR']['scale']
    scans=[json.loads((D/k/'scan.json').read_bytes())['moves']['GENGAR']['fa'] for k in ('r51','r52')]
    ticks=[5,6,7,9,11,12]
    world=np.zeros((len(ticks),25,3,4))
    for i,t in enumerate(ticks):
        pose=simulate(seq,d,t,scans[1]['flags'])
        world[i,:len(joints)]=np.array(pose['world'])[joints,:3]
    w,h,scale=248,202,.205
    meta=dict(width=w,height=h,ground=h-20,scale=scale,
              actors=[dict(mesh=model,clips={'air':dict(n=len(ticks),world=floats(world))})])
    calls=[[0,'air',i,a] for a in (-90,0) for i in range(len(ticks))]
    raw=subprocess.check_output(['node',str(R)],input=(json.dumps(meta)+'\n'+json.dumps(calls)).encode())
    sheet=Image.new('RGB',(w*len(ticks),4*(h+22)+38),'#101a28')
    draw=ImageDraw.Draw(sheet,'RGBA')
    draw.text((12,11),'Gengar    /    Forward air          Orange circles show projected contact. Compare both views for depth.',fill='white')
    for j,(_,_,i,a) in enumerate(calls):
        img=Image.frombytes('RGBA',(w,h),raw[j*w*h*4:(j+1)*w*h*4])
        for k,scan in enumerate(scans):
            x,y=i*w,38+(2*(j//len(ticks))+k)*(h+22)
            sheet.paste(img,(x,y+22))
            label='Front' if a==0 else 'Side'
            draw.text((x+8,y+3),f'R{51+k}     {label}     {ticks[i]}',fill='#83f6d4' if k else '#c9bbff')
            for t,xx,yy,zz,r,*_ in scan['volumes']:
                if t!=ticks[i]:continue
                u=x+w/2+scale*(xx if a==0 else zz)
                v=y+22+meta['ground']-scale*yy
                radius=r*scale
                draw.ellipse((u-radius,v-radius,u+radius,v+radius),fill='#ffa03451',outline='#ffad56')
    sheet.save(D/'Gengar-air.png')


if __name__=='__main__':
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    sheets()
    tongue()
