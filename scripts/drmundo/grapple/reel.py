"""Half-speed silent comparison. One illustration per decoded game tick."""
from clinic import *
from PIL import Image,ImageDraw,ImageFont
import math,subprocess
d=dest()
actor=(d/'duet.json').read_text()
marks=json.loads(actor)['marks']
assert read(d/'build.json')['inputs']==files(PKG)
width,height=370,279
scale=.157
title=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',18)
small=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',14)
text='#f6f4ff';accent='#c5ff8f';pale='#c6bfd7'
frames=[]
actor=json.loads(actor)
solo={**actor,'v':actor['v'][:len(actor['v'])//2],'tris':actor['tris'][:len(actor['tris'])//2]}
for name,wait,throw in [('Miss',0,None),('Inspection',60,'THROW_F'),('Over the shoulder',10,'THROW_B')]:
    body=actor if throw else solo
    steps=[]
    def add(slot,n,phase):steps.extend((slot,t,phase) for t in range(n))
    if not throw:
        add('GRAB',26,'Reach')
        add('IDLE',16,'Again')
    else:
        add('IDLE',8,'Ready')
        add('GRAB',12,'Reach')
        add('GRAB_PULL',18,'Catch')
        add('GRAB_HOLD',wait,'Hold')
        add(throw,marks[throw]['END'],'Throw')
    views=[dict(slot=slot,t=t,ground=height-10,angle=-85,scale=scale,center=180 if throw=='THROW_F' else 0,
                W=width,H=height,base=old) for slot,t,phase in steps for old in (True,False)]
    raw=subprocess.run(['node','--v8-pool-size=1',str(HERE.parent/'specials/draw.js')],
        input=json.dumps([body,views],separators=(',',':')).encode(),stdout=subprocess.PIPE,check=True).stdout
    size=width*height*4
    assert len(raw)==size*len(views)
    for i,(slot,t,phase) in enumerate(steps):
        im=Image.new('RGB',(2*width+3,height+44),'#14121f')
        pen=ImageDraw.Draw(im)
        pen.text((14,9),'M07b',pale,font=title)
        pen.text((width+17,9),d.name,accent,font=title)
        pen.text((width-88,11),'DR. MUNDO',pale,font=small)
        hit=slot=='GRAB' and 10<=t<14
        if throw and slot==throw:
            hit=t==marks[slot]['RELEASE']
            if hit:phase='Release'
            if t>marks[slot]['RELEASE']:phase='Recovery'
        if throw=='THROW_F' and slot=='THROW_F':name='Forward shove'
        pen.text((2*width-11,12),name+'   /   '+phase+'   /   ½×',accent if hit else text,font=small,anchor='ra')
        for j in range(2):
            x=(width+3)*j
            panel=Image.new('RGB',(width,height),'#272336')
            floor=ImageDraw.Draw(panel)
            floor.line((0,height-11,width,height-11),fill='#736987')
            k=2*i+j
            img=Image.frombytes('RGBA',(width,height),raw[k*size:(k+1)*size])
            panel.paste(img,(0,0),img)
            im.paste(panel,(x,40))
        pen.rectangle((0,height+40,round(im.width*(i+1)/len(steps)),height+43),fill=accent if hit else '#997ac3')
        frames.append(im)
# Share a palette between frames to keep the face, metal and clothes stable.
strip=Image.new('RGB',(frames[0].width,frames[0].height*((len(frames)+11)//12)))
for i,frame in enumerate(frames[::12]):strip.paste(frame,(0,i*frame.height))
palette=strip.quantize(colors=256)
frames=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
frames[0].save(d/'reel.gif',save_all=True,append_images=frames[1:],optimize=False,loop=0,
    duration=[(30,40,30)[i%3] for i in range(len(frames))])
with Image.open(d/'reel.gif') as f:
    assert f.n_frames==len(frames)
    print('Decoded',f.n_frames,'half-speed frames',f.size)
    check=Image.new('RGB',(f.width,5*f.height))
    for i,t in enumerate((12,77,102,162,250)):
        f.seek(t)
        check.paste(f,(0,i*f.height))
    check.save(d/'reel-check.png')
