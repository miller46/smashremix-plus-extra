"""Short, in-place offline preview. No captured gameplay or stage movement."""
from review import *
lease()
folder=OUT/sys.argv[1]
new=read(folder/'actor.json')
W,H,F=640,344,286
source=js.read_text().replace('W/2+scale*','p.center+scale*')
script=folder/'render.cjs'
script.write_text(source)
rows=[('MENU_SELECTED','Character select',-21),('RUN','Run',-62),('AIR_JUMP_F','Flight',-50),
      ('RAGE_GROUND','B    /    Dragon Rage',-90),('BEAM_GROUND','Down B    /    Hyper Beam',-90),
      ('USP_GROUND','Up B    /    Body Slam',-81),('LANDING_SPECIAL','Body Slam    /    Landing',-81),
      ('DSMASH','Down Smash',-77),('MENU_VICTORY_2','Victory',-28)]
a=ImageFont.truetype('segoeuib.ttf',20)
b=ImageFont.truetype('segoeui.ttf',15)
frames=[];example=[]
for s,label,angle in rows:
    spell=s.startswith(('RAGE','BEAM'))
    center=167 if spell else 332
    scale=.172 if spell else .191
    cfg=dict(width=W,height=H,ground=F,scale=scale,center=center,actors=[dict(mesh=new['mesh'],clips={s:new['clips'][s]})])
    clips=[(0,s,i,angle) for i in range(0,new['clips'][s]['n']-1,3)]
    raw=subprocess.check_output(['node',script],input=(json.dumps(cfg)+'\n'+json.dumps(clips)).encode())
    seq=np.frombuffer(raw,np.uint8).reshape(-1,H,W,4)
    if s=='RAGE_GROUND':
        muzzle=decode(s)[14,8]@np.r_[(tip-xyz[8])@R[8],1]
        fire=read(OUT/'spell.json')
    group=[]
    for (_,_,t,_),pic in zip(clips,seq):
        im=Image.fromarray(pic[:,:,:3]);draw=ImageDraw.Draw(im)
        if s=='RAGE_GROUND' and t>=14:
            age=t-14
            for face in fire:
                v=(rz(-pi*age/22.5)@np.array([p for p,c in face]).T).T
                draw.polygon([(center+scale*(muzzle[2]+54*age+x),F-scale*(muzzle[1]+y)) for x,y,z in v],fill=tuple(face[0][1][:3]))
        draw.text((22,12),'GIANT DRAGONITE',fill='#ffca65',font=a)
        draw.text((W-22,15),folder.name+'    /    MOTION STUDY',fill='#a2bed0',font=b,anchor='ra')
        draw.text((22,299),label,font=a,fill='#f5f9ff')
        draw.text((W-22,304),'IN PLACE     /     1x',font=b,fill='#91e2f7',anchor='ra')
        group.append(im)
    frames.extend(group*(3 if s=='RUN' else 2 if s=='AIR_JUMP_F' else 1))
    if s in ['MENU_SELECTED','AIR_JUMP_F','RAGE_GROUND','BEAM_GROUND','USP_GROUND','MENU_VICTORY_2']:
        example.append(group[{'MENU_SELECTED':10,'AIR_JUMP_F':4,'RAGE_GROUND':8,'BEAM_GROUND':10,'USP_GROUND':9,'MENU_VICTORY_2':21}[s]])
sheet(example,2,folder/'highlights.png')
frames[0].save(folder/'motion.gif',save_all=True,append_images=frames[1:],duration=50,loop=0,optimize=False,disposal=1)
print(len(frames),'frames at 20 fps')
