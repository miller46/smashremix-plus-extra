"""At matching scale, compare packed poses, projectile cels and the jump prefix."""
from prior import *
from plasma import cel
lease()
folder=OUT/sys.argv[1]
if folder.name=='draft':
    prior=read(folder/'prior.json')
else:
    prior=previous(folder)
old=prior['actors'][0]
new=read(folder/'actor.json')
spell=read(OUT/'spell.json')
W,H,F=638,263,239
js2=folder/'compare.cjs'
js2.write_text(js.read_text().replace('W/2+scale*','p.center+scale*'))
mainfont=ImageFont.truetype('segoeuib.ttf',17)
small=ImageFont.truetype('segoeui.ttf',14)
def draw(slot,step=2):
    ranged=slot.startswith(('RAGE','BEAM'))
    scale=.162 if ranged else .113 if slot=='AIR_JUMP_B' else .152
    center=164 if ranged else 333
    clips=[]
    for a in [old,new]:
        clips.append(dict(mesh=a['mesh'],clips={slot:a['clips'][slot]}))
    cfg=dict(width=W,height=H,ground=182 if slot=='AIR_JUMP_B' else F,scale=scale,center=center,actors=clips)
    frames=[(k,slot,t,-90) for t in range(0,new['clips'][slot]['n']-1,step) for k in (0,1)]
    raw=subprocess.check_output(['node',js2],input=(json.dumps(cfg)+'\n'+json.dumps(frames)).encode())
    arrays=np.frombuffer(raw,np.uint8).reshape(-1,H,W,4)
    if slot=='RAGE_GROUND':
        nozzle=decode(slot)[14,8]@np.r_[(tip-xyz[8])@R[8],1]
    result=[]
    for (k,s,t,view),pic in zip(frames,arrays):
        im=Image.fromarray(pic[:,:,:3]);d=ImageDraw.Draw(im)
        if slot=='RAGE_GROUND' and t>=14:
            age=t-14
            tip0=nozzle if k else prior['origins'][slot]
            for face in (spell[cel(age)] if k else prior['spell']):
                pts=np.array([p for p,c in face])
                if not k:pts=pts@rz(-pi*age/22.5).T
                d.polygon([(center+scale*(tip0[2]+54*age+x),F-scale*(tip0[1]+y)) for x,y,z in pts],fill=tuple(face[0][1][:3]))
        d.text((15,9),folder.name if k else 'D4',fill='#86f6ff' if k else '#d7e0eb',font=mainfont)
        title={'RAGE_GROUND':'Dragon Rage','BEAM_GROUND':'Hyper Beam','AIR_JUMP_B':'Backward flight','USP_GROUND':'Body Slam','LANDING_SPECIAL':'Landing'}[s]
        d.text((88,9),title,font=mainfont,fill='#ffd27a')
        d.text((W-17,13),'IN PLACE     /     '+str(t).zfill(2),font=small,fill='#abbfd4',anchor='ra')
        if k:
            frame=Image.new('RGB',(W,2*H+2),'#345776')
            frame.paste(top,(0,0));frame.paste(im,(0,H+2));result.append(frame)
        else:top=im
    return result
reel=[];still=[]
for s,index in [('RAGE_GROUND',24),('BEAM_GROUND',32),('AIR_JUMP_B',18),('USP_GROUND',24),('LANDING_SPECIAL',2)]:
    frames=draw(s)
    if s=='RAGE_GROUND':
        sheet([frames[i].crop((0,H+2,475,2*H+2)) for i in (6,7,8,9,10,11,12,13)],2,folder/'ignition.png')
    still.append(frames[index//2])
    reel+=frames*(2 if s=='AIR_JUMP_B' else 1)
sheet(still[:4],2,folder/'changes.png')
delay=([30,40,30]*(1+len(reel)//3))[:len(reel)]
reel[0].save(folder/'compare.gif',save_all=True,append_images=reel[1:],duration=delay,loop=0,optimize=False,disposal=1)
