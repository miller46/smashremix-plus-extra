"""Side and front view of the real hand anchor against Jim's native victim tracks."""
import base64
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from source import NAME
from paired_view import combined, together
from review import read,render,encode


def pairs(cases,people,out,dest):
    case,=cases
    actor=read(out/'actor.json')['mesh']
    other=dict(actor)
    colors=np.frombuffer(base64.b64decode(actor['corners']),'<f4').copy().reshape(-1,6)
    colors[:,4:6]*=.55
    other['corners']=encode(colors.tobytes())
    frames=[]
    for slot,n in [('GRAB_PULL',15),('THROW_F',17),('THROW_B',19)]:
        frames+=together(case,NAME,people[NAME]['scale'],slot,n)
    view=combined(actor,other,frames)
    meta=dict(actors=[view],width=324,height=280,ground=258,scale=.227,studio=False)
    ids=[*range(32),*range(15),*range(32,51)]
    pics=render(meta,[(0,'pair',2*t,v) for t in ids for v in (0,90)])
    images=[]
    for i,t in enumerate(ids):
        p=Image.new('RGB',(648,307),'#121929')
        for k in range(2):p.paste(pics[2*i+k],(324*k,0))
        caption='Grab pull' if t<15 else 'Forward throw' if t<32 else 'Back throw'
        ImageDraw.Draw(p).text((12,284),caption+'     /     Jim mirror     /     Offline fixture through release',
                                  fill='white',font=ImageFont.truetype('arial.ttf',14))
        images.append(p)
    images[0].save(dest/'pairs.gif',save_all=True,append_images=images[1:],loop=0,
                   duration=[20,10,20]*(len(images)//3),optimize=False)
    summary=Image.new('RGB',(648,307*3))
    for i,k in enumerate((13,29,61)):summary.paste(images[k],(0,i*307))
    summary.save(dest/'grips.png')
