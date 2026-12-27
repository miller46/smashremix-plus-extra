"""Self-contained, same-camera comparison. No emulator automation."""
import json
from display import RASTER, WORK, PKG, read, sheet


def generate(out,actor):
    prior={'C01':'C01','C02':'C01','C03':'C02','C04':'C03'}
    baseline=WORK/prior.get(out.name,'C04')/'actor.json'
    if baseline.exists() and out.name!='C01':
        before=read(baseline)
    elif (WORK/'source.json').exists():
        before=read(WORK/'source.json')
    else:
        before=dict(name='',clips={},mesh=actor['mesh'])
    labels={}
    records=read(PKG/'animation_sources.json')
    for k,v in records.items():
        m=v['markers']
        if 'HIT_ON' in m:
            labels[k]=f"Active ticks {m['HIT_ON']}–{m['HIT_OFF']-1}"
            if 'HIT_2_ON' in m:
                labels[k]+=f" and {m['HIT_2_ON']}–{m['HIT_2_OFF']-1}"
        elif 'RELEASE' in m:
            labels[k]=f"Release on tick {m['RELEASE']}"
    if 'DSP_GROUND' in records:
        growth(out,actor)
        for slot in ('DSP_GROUND','DSP_AIR'):
            labels[slot]='Gulp on tick 26. Select the three-gulp preview for consecutive uses.'
    # Place match flow first, then the contact families. Adjacent clips play
    # independently, without simulating a game transition.
    order=['REST','MENU_WAIT','MENU_SELECTED','ENTRY_START','ENTRY_END','IDLE','WALK_SLOW','WALK_MEDIUM','WALK_FAST',
           'DASH','RUN','RUN_TURN','RUN_BRAKE','TURN','CROUCH','CROUCH_IDLE','CROUCH_END','JUMP_SQUAT',
           'JUMP_F','AIR_JUMP_F','FALL_AERIAL','LANDING_HEAVY','JUMP_B','AIR_JUMP_B','FALL','LANDING_LIGHT',
           'NSP_GROUND','NSP_AIR','DSP_GROUND','DSP_AIR','USP_GROUND','USP_AIR','FALL_SPECIAL','LANDING_SPECIAL',
           'JAB_1','JAB_2','DASH_ATTACK','FTILT_HIGH','FTILT','FTILT_LOW','UTILT','DTILT','FSMASH','USMASH','DSMASH',
           *[k for s in ('NAIR','FAIR','BAIR','UAIR','DAIR') for k in (s,'LANDING_'+s)],
           'GRAB','GRAB_PULL','THROW_F','THROW_B','TAUNT','MENU_VICTORY_1','MENU_VICTORY_2','MENU_LOSE']
    clips=actor['clips']
    assert set(clips)<=set(order)
    actor=dict(actor,clips={k:clips[k] for k in order if k in clips})
    player(out/'index.html',before,actor,labels)
    for i in range(1,len(order),10):
        rows=[]
        for k in order[i:i+10]:
            if k not in clips: continue
            n=clips[k]['n']-1
            times=[round(n*j/6) for j in range(7)]
            m=records[k]['markers']
            if 'HIT_ON' in m:
                times=[0,max(1,m['HIT_ON']-3),m['HIT_ON'],m['HIT_OFF']-1,(m['HIT_OFF']+n)//2,n-4,n]
            rows.extend((0,k,t,-90) for t in times)
        if rows:
            # Preserve the local root rotation below the origin in the backflip.
            flip=any(k=='AIR_JUMP_B' for _,k,_,_ in rows)
            sheet([actor],rows,out/f'poses-{i}.png',columns=7,w=195 if flip else 175,
                  h=226 if flip else 169,scale=.175,clearance=57 if flip else 0)
    if 'NSP_GROUND' in clips:
        sheet([actor],[(0,k,t,a) for k in ('NSP_GROUND','USP_AIR','DSP_GROUND','DSP_AIR')
             for t,a in [(5,-75),(10,-39),(16,-90),(16,0),(22,-90)]],out/'specials.png',5,275,254,.24)


def player(path,before,actor,labels,initial='IDLE'):
    meta=dict(actors=[before,actor],width=452,height=408,ground=300,scale=.341,labels=labels)
    template=RASTER.parents[1]/'cartman/view.html'
    html=template.read_text(encoding='utf8').replace('/*RASTER*/',RASTER.read_text(encoding='utf8'))
    if initial!='IDLE':
        html=html.replace(":'IDLE');request",":'"+initial+"');request").replace("names.length-1","names.length")
    path.write_text(html.replace('/*DATA*/',json.dumps(meta,separators=(',',':'))),encoding='utf8')

def growth(out,actor):
    """Run the packed Gulp and pause in idle between uses at the verified sizes."""
    from review import render
    from PIL import Image,ImageDraw,ImageFont
    actors=[]
    for i,multi in enumerate((1,1.25,1.5,1.875)):
        mesh=dict(actor['mesh'],scale=actor['mesh']['scale']*multi)
        actors.append(dict(name=f'{multi}x',mesh=mesh,
            clips={k:actor['clips'][k] for k in ('DSP_GROUND','IDLE')}))
    frames=[(0,'IDLE',t,-90) for t in range(19)]
    for i in range(3):
        frames.extend((i+int(t>=26),'DSP_GROUND',t,-90) for t in range(62))
        frames.extend((i+1,'IDLE',t,-90) for t in range(43 if i==2 else 22))
    pics=render(dict(actors=actors,width=396,height=364,ground=344,scale=.314,studio=False),frames[::2])
    output=[]
    bold=ImageFont.truetype('ariblk.ttf',18)
    label=ImageFont.truetype('arialbd.ttf',15)
    for pic,(level,*_) in zip(pics,frames[::2],strict=True):
        plate=Image.new('RGB',(396,418),'#0e1621')
        plate.paste(pic,(0,54))
        d=ImageDraw.Draw(plate)
        d.text((16,8),'WEIGHT GAIN 4000',font=bold,fill='#ffdf4d')
        d.text((16,31),'Down + B    /    '+out.name+'    /    Offline preview',font=label,fill='#dae5f0')
        for j in range(3):
            d.rounded_rectangle((293+j*30,19,316+j*30,35),radius=3,fill='#f8d447' if j<level else '#48566c')
        output.append(plate)
    output[0].save(out/'beefcake.gif',save_all=True,append_images=output[1:],loop=0,
        duration=[30,30,40]*(len(output)//3)+[30,40][:len(output)%3],disposal=2)
    sheet(actors,[(i,'IDLE',0,-90) for i in range(4)],out/'growth.png',columns=4,w=290,h=315,scale=.279)
