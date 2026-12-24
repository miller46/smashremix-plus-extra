"""Offline animation preview with a projected Up B. No captured gameplay."""
from review import *
from plasma import cel
lease()
folder=OUT/sys.argv[1]
new=read(folder/'actor.json')
size=new['mesh']['scale']
W,H,F=640,344,286
source=js.read_text().replace('W/2+scale*','p.center+scale*')
script=folder/'render.cjs'
script.write_text(source)
rows=[('MENU_SELECTED','Character select',-21),('RUN','Run',-62),('AIR_JUMP_B','Backward flight',-68),
      ('RAGE_GROUND','B    /    Dragon Rage',-90),('BEAM_GROUND','Down B    /    Hyper Beam',-90),
      ('USP_GROUND','Up B    /    Body Slam',-81),('LANDING_SPECIAL','Body Slam    /    Landing',-81),
      ('USMASH','Up Smash',-90),('DSMASH','Down Smash',-77),('MENU_VICTORY_2','Victory',-28)]
a=ImageFont.truetype('segoeuib.ttf',20)
b=ImageFont.truetype('segoeui.ttf',15)
frames=[];example=[]
for s,label,angle in rows:
    spell=s.startswith(('RAGE','BEAM'))
    center=167 if spell else 332
    body=s in ('USP_GROUND','LANDING_SPECIAL')
    scale=(.131 if body else .162 if spell else .185)/size
    clip=new['clips'][s].copy()
    if s=='USP_GROUND':
        # Illustrate a same-level floor. Actual map contacts depend on the stage.
        y=0.;speed=89.
        w=np.frombuffer(base64.b64decode(clip['world']),np.float32).reshape(-1,25,3,4).copy()
        for i in range(7,len(w)):
            speed=speed-2.45 if i<16 else max(0.,(18-i)*18) if i<20 else -112.
            y+=speed
            if y<=0:
                clip['n']=i+1
                break
            w[i,:,:,3]+=np.array([0.,y/size,0.])
        clip['world']=b64(w)
    cfg=dict(width=W,height=H,ground=F,scale=scale,center=center,actors=[dict(mesh=new['mesh'],clips={s:clip})])
    clips=[(0,s,i,angle) for i in range(0,clip['n']-1,3)]
    raw=subprocess.check_output(['node',script],input=(json.dumps(cfg)+'\n'+json.dumps(clips)).encode())
    seq=np.frombuffer(raw,np.uint8).reshape(-1,H,W,4)
    if s=='RAGE_GROUND':
        muzzle=size*decode(s)[14,8]@np.r_[(tip-xyz[8])@R[8],1]
        fire=read(OUT/'spell.json')
    group=[]
    for (_,_,t,_),pic in zip(clips,seq):
        im=Image.fromarray(pic[:,:,:3]);draw=ImageDraw.Draw(im)
        if s=='RAGE_GROUND' and t>=14:
            age=t-14
            for face in fire[cel(age)]:
                v=np.array([p for p,c in face])
                draw.polygon([(center+scale*(muzzle[2]+54*age+x),F-scale*(muzzle[1]+y)) for x,y,z in v],fill=tuple(face[0][1][:3]))
        draw.text((22,12),'GIANT DRAGONITE',fill='#ffca65',font=a)
        draw.text((W-22,15),folder.name+'    /    MOTION STUDY',fill='#a2bed0',font=b,anchor='ra')
        draw.text((22,299),label,font=a,fill='#f5f9ff')
        draw.text((W-22,304),('PROJECTED     /     1x' if body else 'IN PLACE     /     1x'),font=b,fill='#91e2f7',anchor='ra')
        group.append(im)
    if s=='USP_GROUND':start=len(frames)
    frames.extend(group*(3 if s=='RUN' else 2 if s=='AIR_JUMP_B' else 1))
    if s=='LANDING_SPECIAL':
        sequence=frames[start:]
        sequence[0].save(folder/'body-slam.gif',save_all=True,append_images=sequence[1:],
            duration=[50]*(len(sequence)-1)+[420],loop=0,optimize=False,disposal=1)
        sheet(sequence,5,folder/'arc.png')
    if s in ['MENU_SELECTED','AIR_JUMP_B','RAGE_GROUND','BEAM_GROUND','USP_GROUND','MENU_VICTORY_2']:
        example.append(group[{'MENU_SELECTED':10,'AIR_JUMP_B':4,'RAGE_GROUND':8,'BEAM_GROUND':10,'USP_GROUND':7,'MENU_VICTORY_2':21}[s]])
sheet(example,2,folder/'highlights.png')
frames[0].save(folder/'motion.gif',save_all=True,append_images=frames[1:],duration=50,loop=0,optimize=False,disposal=1)
print(len(frames),'frames at 20 fps')
