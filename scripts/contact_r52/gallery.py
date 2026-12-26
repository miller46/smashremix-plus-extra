"""Compare the supplied mesh and exported animation tracks at identical scale."""
import base64,json,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scripts.gengar_figatree_runtime import simulate,decode_tracks
from ghost import CLIPS,flags
from review import R,gengar_mesh,floats

def render(E,D):
    source=D.parent/'polish-r51/workspace/extra_characters/Gengar'
    actor=(source/'character.bin').read_bytes()
    if (E/'Gengar/character.bin').exists():assert actor==(E/'Gengar/character.bin').read_bytes()
    joints,model=gengar_mesh(actor)
    verts=np.frombuffer(base64.b64decode(model['verts']),dtype='<f4').reshape(-1,4)
    points=np.c_[verts[:,1:],np.ones(len(verts))]
    joint=verts[:,0].astype(int)
    clips={}
    report={}
    for name in CLIPS:
        report[name]={}
        for ver,folder in [('R51',source),('R52',E/'Gengar')]:
            data=(folder/'animations'/(name+'.bin')).read_bytes()
            seq=decode_tracks(data,flags(name),actor)
            count=len(seq[1])
            w=np.zeros((count,25,3,4))
            low=[]
            for t in range(count):
                pose=simulate(data,actor,t,flags(name))
                w[t,:len(joints)]=np.array(pose['world'])[joints,:3]
                low.append(np.min((w[t,joint,1,:]*points).sum(axis=1)))
            clips[ver+name]=dict(n=count,world=floats(w))
            y=w[:,0,1,3]
            report[name][ver]=dict(samples=count,bob=round(float(np.ptp(y)),2),
                low=round(float(min(low)),2),max_clearance=round(float(max(low)),2))
            if ver=='R51':prev=w
            else:
                assert np.allclose(w[-1],prev[-1])
                if name!='CATCH_PULL':assert np.allclose(w[0],prev[0])
    (D/'motion-range.json').write_text(json.dumps(report,indent=2))
    meta=dict(width=432,height=456,ground=406,scale=.51,actors=[dict(mesh=model,clips=clips)])
    html=(Path(__file__).with_name('player.html').read_text(encoding='utf8')
          .replace('/*raster*/',R.read_text()).replace('/*motion*/',json.dumps(meta))
          .replace('/*list*/',json.dumps(CLIPS)))
    (D/'Gengar.html').write_text(html,encoding='utf8')
    w,h=166,174
    meta.update(width=w,height=h,scale=.199,ground=h-18)
    for page in range(0,len(CLIPS),5):
        keys=CLIPS[page:page+5]
        calls=[]
        for name in keys:
            N=clips['R52'+name]['n']
            for version in ('R51','R52'):
                for a,t in [(-68,0),(-68,.21),(-68,.39),(-68,.55),(-68,.76),(-68,.92),(0,.42),(-90,.42)]:
                    calls.append([0,version+name,round((N-1)*t),a])
        raw=subprocess.check_output(['node',str(R)],input=(json.dumps(meta)+'\n'+json.dumps(calls)).encode())
        sheet=Image.new('RGB',(8*w,2*len(keys)*(h+18)),(12,20,32))
        draw=ImageDraw.Draw(sheet)
        for i,(_,k,t,a) in enumerate(calls):
            x,y=i%8*w,i//8*(h+18)
            sheet.paste(Image.frombytes('RGBA',(w,h),raw[i*w*h*4:(i+1)*w*h*4]),(x,y+18))
            draw.text((x+4,y+2),f'{k[:3]} {k[3:]}  {t}',fill='#83f6d4' if k[:3]=='R52' else '#c9bbff')
        sheet.save(D/f'Gengar-{page//5}.png')
