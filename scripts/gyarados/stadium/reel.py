"""Play the actual exported poses. Show Waterfall's projected travel separately."""
from review import *
from plasma import cel
lease()
folder=OUT/sys.argv[1]
new=read(folder/'actor.json')
size=new['mesh']['scale']
W,H=680,352
script=folder/'render.cjs'
script.write_text(js.read_text().replace('W/2+scale*','p.center+scale*'))
rows=[('MENU_SELECTED','Character select',-19),('IDLE','Watchful idle',-72),
      ('RUN','Swimming rush',-68),('AIR_JUMP_F','Forward stroke',-78),('AIR_JUMP_B','Backstroke',-71),('JAB_1','Warning bite',-90),
      ('USMASH','Rising scoop',-90),('FSMASH','Crunch',-80),
      ('RAGE_GROUND','B    /    Hydro Pump',-90),('BEAM_GROUND','Down B    /    Whirlpool',-79),
      ('USP_GROUND','Up B    /    Waterfall',-80),('FALL_SPECIAL','Fall after Waterfall',-80),
      ('LANDING_SPECIAL','Waterfall    /    Landing',-80),('BAIR','Tail whip',-74),
      ('TAUNT','Challenge',-49),('MENU_VICTORY_2','Victory',-35)]
a=ImageFont.truetype('segoeuib.ttf',20)
b=ImageFont.truetype('segoeui.ttf',14)
frames=[];example=[];key=[]
for s,label,angle in rows:
    pump=s=='RAGE_GROUND';rise=s in ('USP_GROUND','FALL_SPECIAL','LANDING_SPECIAL')
    center=163 if pump else 337
    F=253 if rise else 300
    scale=.074 if rise else .101 if pump else .124
    clip=new['clips'][s].copy()
    if s=='USP_GROUND':y=0.;vy=0.
    if rise and s!='LANDING_SPECIAL':
        w=np.frombuffer(base64.b64decode(clip['world']),np.float32).reshape(-1,25,3,4).copy()
        for i in range(7 if s=='USP_GROUND' else 0,len(w)):
            vy=6*(24-i) if s=='USP_GROUND' and i<24 else max(-60,vy-2.45)
            y+=vy
            if y<=0:
                clip['n']=i+1
                break
            w[i,:,:,3]+=np.array([0.,y/size,0.])
        clip['world']=b64(w)
    cfg=dict(width=W,height=H,ground=F,scale=scale,center=center,actors=[dict(mesh=new['mesh'],clips={s:clip})])
    clips=[(0,s,i,angle) for i in range(0,clip['n']-1,3)]
    raw=subprocess.check_output(['node',script],input=(json.dumps(cfg)+'\n'+json.dumps(clips)).encode())
    seq=np.frombuffer(raw,np.uint8).reshape(-1,H,W,4)
    if pump:
        muzzles=decode(s)[:,8]@np.r_[(tip-xyz[8])@R[8],1]*size
        splash=read(OUT/'spell.json')
    group=[]
    for (_,_,t,_),pic in zip(clips,seq):
        im=Image.fromarray(pic[:,:,:3]);draw=ImageDraw.Draw(im)
        if pump:
            for release in [10,16,22]:
                age=t-release
                if age<0 or age>=29:continue
                muzzle=muzzles[release]
                for face in splash[cel(age)]:
                    draw.polygon([(center+scale*(muzzle[2]+108*age+x),F-scale*(muzzle[1]+y)) for (x,y,z),c in face],fill=tuple(face[0][1][:3]))
        draw.text((22,12),'GIANT GYARADOS',fill='#76e8ff',font=a)
        draw.text((W-22,15),folder.name+'    /    MOTION STUDY',fill='#a2bed0',font=b,anchor='ra')
        draw.text((22,312),label,font=a,fill='#f5f9ff')
        draw.text((W-22,316),'PROJECTED     /     1x' if rise else 'IN PLACE     /     1x',font=b,fill='#91e2f7',anchor='ra')
        group.append(im)
    if s=='USP_GROUND':start=len(frames)
    frames+=group*(2 if s in ('RUN','AIR_JUMP_B','AIR_JUMP_F') else 1)
    if s=='LANDING_SPECIAL':
        sequence=frames[start:]
        sequence[0].save(folder/'waterfall.gif',save_all=True,append_images=sequence[1:],duration=50,loop=0,disposal=1)
    if s in ['MENU_SELECTED','USMASH','RAGE_GROUND','BEAM_GROUND','USP_GROUND','MENU_VICTORY_2']:
        example.append(group[{'MENU_SELECTED':9,'USMASH':5,'RAGE_GROUND':9,'BEAM_GROUND':7,'USP_GROUND':5,'MENU_VICTORY_2':21}[s]])
sheet(example,2,folder/'highlights.png')
frames[0].save(folder/'motion.gif',save_all=True,append_images=frames[1:],duration=50,loop=0,optimize=False,disposal=1)
# Frame-ordered strips for inspecting the full reel where GIF viewers
# expose only the cover. A row is half a second of match-speed motion.
for i in range(0,len(frames),150):
    sheet([im.resize((170,88),Image.Resampling.LANCZOS) for im in frames[i:i+150]],10,folder/f'frames-{i}.png')
print(len(frames),'frames at 20 fps')
