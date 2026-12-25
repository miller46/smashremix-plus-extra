"""Render the last delivered G4 next to the proposed fighter on identical ticks."""
from review import *
from plasma import cel
lease()
name=sys.argv[1]
draft=name=='study'
folder=OUT/name
folder.mkdir(exist_ok=True)
old=OUT/'G4'
labels={'IDLE':'Idle','RUN':'Swim','AIR_JUMP_F':'Forward stroke','AIR_JUMP_B':'Backstroke','FALL_AERIAL':'Descent',
        'RAGE_GROUND':'Hydro Pump','BEAM_GROUND':'Whirlpool','USP_GROUND':'Waterfall (projected)','FALL_SPECIAL':'Waterfall descent'}
a=read(old/'actor.json')
if draft:
    clips={s:decode(s) for s in labels}
    b=actor(clips=clips);b['mesh']['scale']=1.5
else:
    b=read(folder/'actor.json')
    assert read(folder/'build.json')['sha256']==sha(next(folder.glob('*.z64')))
def jet_data(directory):
    raw=(directory/'index.html').read_text(encoding='utf8')
    data=json.loads(raw.split('const cfg=',1)[1].split(', draw=study(cfg)',1)[0])
    return data['spell'],{int(k):v for k,v in data['pulses']['RAGE_GROUND'].items()}
pairs=[jet_data(old)]
if draft:
    mouths=clips['RAGE_GROUND'][:,8]@np.r_[(tip-xyz[8])@R[8],1]*1.5
    pairs.append((read(OUT/'spell.json'),{t:mouths[t] for t in (10,16,22)}))
else:pairs.append(jet_data(folder))
js_out=folder/'water-study.cjs'
js_out.write_text(js.read_text().replace('W/2+scale*','p.center+scale*'))
font=ImageFont.truetype('segoeuib.ttf',16)
tiny=ImageFont.truetype('segoeui.ttf',14)
W,H=504,290
def draw(s,ticks):
    pump=s=='RAGE_GROUND';rise=s=='USP_GROUND'
    scale=.078 if pump else .067 if rise else .103
    mid=143 if pump else 253
    ground=222 if s in ('USP_GROUND','FALL_SPECIAL') else 229
    actors=[]
    for g in [a,b]:
        clip=g['clips'][s].copy()
        if rise:
            w=np.frombuffer(base64.b64decode(clip['world']),np.float32).reshape(-1,25,3,4).copy()
            y=vy=0.
            for i in range(7,len(w)):
                vy=6*(24-i) if i<24 else max(-60,vy-2.45)
                y+=vy
                w[i,:,:,3]+=np.array([0.,y/g['mesh']['scale'],0.])
            clip['world']=b64(w)
        actors.append(dict(mesh=g['mesh'],clips={s:clip}))
    cfg=dict(width=W,height=H,scale=scale,center=mid,ground=ground,actors=actors)
    frames=[(i,s,t,-90 if pump else -76) for t in ticks for i in (0,1)]
    raw=subprocess.check_output(['node',js_out],input=(json.dumps(cfg)+'\n'+json.dumps(frames)).encode())
    pix=np.frombuffer(raw,np.uint8).reshape(-1,H,W,4)
    pics=[]
    for j,t in enumerate(ticks):
        im=Image.new('RGB',(2*W,H))
        for k,label in enumerate(('G4',name)):
            tile=Image.fromarray(pix[j*2+k,:,:,:3])
            pen=ImageDraw.Draw(tile)
            if pump:
                cells,muzzles=pairs[k]
                for release,pt in muzzles.items():
                    age=t-release
                    if age<0 or age>=(29 if k else 55):continue
                    idx=cel(age)
                    for tri in cells[idx]:
                        pen.polygon([(mid+scale*(pt[2]+(108 if k else 54)*age+x),ground-scale*(pt[1]+y)) for (x,y,z),c in tri],fill=tuple(tri[0][1][:3]))
            pen.text((17,11),label+'     /     '+labels[s],fill='#75eaff' if k else '#b0c1d5',font=font)
            pen.text((W-16,13),str(t).zfill(2),font=tiny,fill='#b5c9dc',anchor='ra')
            im.paste(tile,(W*k,0))
        pics.append(im)
    return pics

frames=[];highlights=[];samples=[];specials=[]
for s in labels:
    n=b['clips'][s]['n']-1
    ticks=list(range(0,n,3)) if not draft else list(range(0,n,max(1,n//6)))[:6]
    if s=='RAGE_GROUND' and draft:ticks=[9,12,15,24,30,36]
    seq=draw(s,ticks)
    if s in ('RAGE_GROUND','BEAM_GROUND','USP_GROUND','FALL_SPECIAL'):specials.extend(seq)
    frames+=seq*(3 if s=='RUN' else 2 if s in ('RAGE_GROUND','BEAM_GROUND','USP_GROUND') else 1)
    if s in ('RUN','RAGE_GROUND','BEAM_GROUND','USP_GROUND','AIR_JUMP_F'):
        target={'RUN':8,'RAGE_GROUND':24,'BEAM_GROUND':29,'USP_GROUND':14,'AIR_JUMP_F':10}[s]
        highlights.append(seq[min(range(len(ticks)),key=lambda i:abs(ticks[i]-target))])
    samples.extend(im.crop((W,0,2*W,H)).resize((240,138),Image.Resampling.LANCZOS) for im in seq)
sheet(highlights,1,folder/'water.png')
for i in range(0,len(samples),60):sheet(samples[i:i+60],6,folder/f'swim-{i}.png')
if not draft:
    specials[0].save(folder/'specials.gif',save_all=True,append_images=specials[1:],duration=50,disposal=1,loop=0)
    frames[0].save(folder/'water.gif',save_all=True,append_images=frames[1:],duration=50,disposal=1,loop=0)
print('G4 vs',name,len(frames),'paired frames')
