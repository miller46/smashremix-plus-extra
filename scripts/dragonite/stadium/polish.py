"""Compare the installed shapes, reach and acting at matched camera scales."""
from prior import *
lease()
folder=OUT/sys.argv[1]
prior=previous(folder)
actors=[prior['actors'][0],read(folder/'actor.json')]
roster=read(folder/'roster.json')
baseline=OUT/'D6'
contacts=[read(d/'contact.json')['routes'] for d in (baseline,folder)]
big=ImageFont.truetype('segoeuib.ttf',18)
small=ImageFont.truetype('segoeui.ttf',14)
W,H,F=500,342,310
script=folder/'compare.cjs'
script.write_text(js.read_text().replace('W/2+scale*','p.center+scale*'))

def draw(slot,title,ticks,angle=-90,scale=.133,center=242):
    clips=[dict(mesh=a['mesh'],clips={slot:a['clips'][slot]}) for a in actors]
    cfg=dict(width=W,height=H,ground=F,scale=scale,center=center,actors=clips)
    frames=[(k,slot,t,angle) for t in ticks for k in (0,1)]
    raw=subprocess.check_output(['node',script],input=(json.dumps(cfg)+'\n'+json.dumps(frames)).encode())
    arrays=np.frombuffer(raw,np.uint8).reshape(-1,H,W,4)
    result=[]
    for (k,s,t,view),pic in zip(frames,arrays):
        im=Image.fromarray(pic[:,:,:3]);d=ImageDraw.Draw(im,'RGBA')
        tag=folder.name if k else 'D6'
        d.text((16,9),tag,fill='#86f6ff' if k else '#d7e0eb',font=big)
        d.text((65,9),title,font=big,fill='#ffd27a')
        d.text((W-17,13),'FRAME    '+str(t).zfill(2),font=small,fill='#abbfd4',anchor='ra')
        if slot=='IDLE' and view==-90:
            y=F-scale*roster['GBOWSER']['idle_height']
            for x in range(18,W-15,13):d.line((x,y,x+6,y),fill=(150,235,255,165))
            d.text((16,y-24),'Giga Bowser',font=small,fill='#ade1f4')
            label='Idle height at the same camera scale'
        elif slot=='IDLE':
            label='Back and tail joint'
        else:
            def circle(z,y,r,col,opacity):
                x=center+scale*z;y=F-scale*y;r*=scale
                d.ellipse((x-r,y-r,x+r,y+r),fill=(*col,opacity),outline=(*col,224),width=2)
            hits=dict(contacts[k][s]['hits']).get(t,[])
            for z,y,r,_ in hits:
                mult=1 if k else actors[0]['mesh']['scale']
                circle(mult*z,mult*y,r,(255,149,71),22)
            for x,y,z,r in roster['MARIO']['frames'][0]:
                circle(450-z,y,r,(103,237,255),98)
            label='Orange   /   attack        Cyan   /   standing Mario at 450'
        d.rectangle((0,F+1,W,H),fill='#151f2e')
        d.text((16,H-25),label,font=small,fill='#b8d0e0')
        if k:
            frame=Image.new('RGB',(2*W+2,H),'#345776')
            frame.paste(left,(0,0));frame.paste(im,(W+2,0));result.append(frame)
        else:left=im
    return result

reel=[];still=[];delay=[]
for name,title,ticks,angle,scale,center,key in [
    ('IDLE','Rear',range(0,36,2),180,.15,250,0),
    ('IDLE','Size',range(0,36,2),-90,.143,250,26),
    ('USMASH','Up Smash',range(0,43),-90,.132,254,13),
    ('JAB_1','Jab',range(0,25),-90,.134,250,5),
    ('BEAM_GROUND','Hyper Beam',range(0,66),-90,.079,130,27)]:
    frames=draw(name,title,ticks,angle,scale,center)
    still.append(frames[ticks.index(key)])
    reel.extend(frames)
    delay.extend([350 if t==key else 40 for t in ticks])
sheet(still,1,folder/'changes.png')
reel[0].save(folder/'compare.gif',save_all=True,append_images=reel[1:],duration=delay,loop=0,optimize=False,disposal=1)

# Normalize only this strip to inspect the actual colour change up close.
actors[0]['mesh']['scale']=actors[1]['mesh']['scale']
rows=[]
for angle in [180,-142,-112]:
    frames=raster(actors,[(i,'IDLE',0,angle) for i in [0,1]],510,.284,.95)
    rows.extend([im.crop((99,245,411,480)) for im in frames])
sheet(rows,2,folder/'hips.png',['D6',folder.name]*3)
