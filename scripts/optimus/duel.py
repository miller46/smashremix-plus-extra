"""Synchronized packed poses with the two measured Up B flight paths."""
import base64
import json
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scripts.optimus.preview import render, floats


def publish(out, paths):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    src=(out/'index.html').read_text(encoding='utf8')
    data=json.JSONDecoder().raw_decode(src.split('const p=',1)[1])[0]
    actors=data['actors']
    rows=[]
    w,h=302,308
    for key,delay in [('AXE',14),('DSMASH',14),('BOOST',0)]:
        wide=key=='BOOST'
        refs=data['sets'][key]
        frames=data['sets']['IDLE'][:delay]+refs
        subset={}
        scheduled=[]
        for clip,t,new,old in frames:
            for id in (old,new):
                if id not in subset:
                    subset[id]=dict(mesh=actors[id]['mesh'],clips={})
                dest=subset[id]['clips']
                if clip not in dest:
                    item=actors[id]['clips'][clip].copy()
                    if wide:
                        a=np.frombuffer(base64.b64decode(item['world']),'<f4').copy().reshape(-1,25,3,4)
                        arc=paths['before' if id==old else 'after']['vertical']['path']
                        offsets=np.array([[0,0]]+arc)/1.11
                        a[:len(offsets),:,2,3]+=offsets[:,0,None]-310
                        a[:len(offsets),:,1,3]+=offsets[:,1,None]+310
                        item['world']=floats(a)
                    dest[clip]=item
                scheduled.append((list(subset).index(id),clip,t,-83 if key=='DSMASH' else -78))
        meta=dict(actors=list(subset.values()),width=w,height=h,ground=h+1 if wide else h-16,
                  scale=.115 if wide else .298)
        pictures=render(meta,scheduled)
        label={'AXE':'Neutral B    /    Energon axe','DSMASH':'Down smash    /    Ground impact',
               'BOOST':'Up B    /    Same airborne start'}[key]
        for i,(s,t,_,_) in enumerate(frames):
            image=Image.new('RGB',(2*w+2,h+58),'#101929')
            for side,title in enumerate(('P03',out.name)):
                x=(w+2)*side
                image.paste(pictures[i*2+side],(x,30))
                draw=ImageDraw.Draw(image)
                color='#ced7e6' if not side else '#77e5ff'
                draw.text((x+10,6),title,fill=color,font=ImageFont.truetype('arialbd.ttf',16))
                if wide:
                    arc=paths['after' if side else 'before']['vertical']['path']
                    altitude=arc[t-1][1] if t else 0
                    draw.text((x+w-10,15),f'{altitude:+,.0f} units',font=ImageFont.truetype('arialbd.ttf',14),
                              anchor='rm',fill=color)
            draw.text((w+1,h+44),label,font=ImageFont.truetype('arial.ttf',14),anchor='mm',fill='white')
            rows.append(image.quantize(168))
    durations=[10*(round((i+1)*5/3)-round(i*5/3)) for i in range(len(rows))]
    durations[-1]=700
    rows[0].save(out/'changes.gif',save_all=True,append_images=rows[1:],duration=durations,loop=0,optimize=False)
    for index in (32,83,len(rows)-1):
        rows[index].save(out/('compare-'+str(index)+'.png'))
