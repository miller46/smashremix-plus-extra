"""Half-speed silent comparison. One illustration per decoded game tick."""
from ward import *
from PIL import Image,ImageDraw,ImageFont
import math,subprocess
d=dest()
actor=(d/'actor.json').read_text()
marks=json.loads(actor)['marks']
assert read(d/'build.json')['inputs']==files(PKG)
width,height=340,287
scale=.160
title=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',18)
small=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',14)
text='#f6f4ff';accent='#c5ff8f';pale='#c6bfd7'
frames=[]
for s,name,cut in zip(AERIALS,['Neutral','Forward','Back','Up','Down'],(12,16,14,11,18)):
    landing='LANDING_'+s
    steps=[('JUMP_F',t,round(46*math.sin((t+1)*math.pi/32))) for t in range(16)]
    steps+=[(s,t,min(46,6*(cut+1-t))) for t in range(cut+1)]
    steps+=[(landing,t,0) for t in range(marks[landing]['END'])]
    steps+=[('IDLE',t,0) for t in range(15)]
    views=[dict(slot=slot,t=t,ground=height-11-lift,angle=-85,scale=scale,center=0,
                W=width,H=height,base=old) for slot,t,lift in steps for old in (True,False)]
    raw=subprocess.run(['node','--v8-pool-size=1',str(HERE.parent/'specials/draw.js')],
        input=('['+actor+','+json.dumps(views)+']').encode(),stdout=subprocess.PIPE,check=True).stdout
    size=width*height*4
    assert len(raw)==size*len(views)
    for i,(slot,t,lift) in enumerate(steps):
        im=Image.new('RGB',(2*width+3,height+44),'#14121f')
        pen=ImageDraw.Draw(im)
        pen.text((14,9),'M06',pale,font=title)
        pen.text((width+17,9),d.name,accent,font=title)
        pen.text((width-88,11),'DR. MUNDO',pale,font=small)
        hit=slot==s and marks[s]['HIT_ON']<=t<marks[s]['HIT_OFF']
        phase='Landing' if slot==landing else 'Contact' if hit else 'Jump' if slot=='JUMP_F' else 'Ready' if slot=='IDLE' else 'Air'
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
    for i,t in enumerate((26,89,152,212,272)):
        f.seek(t)
        check.paste(f,(0,i*f.height))
    check.save(d/'reel-check.png')
