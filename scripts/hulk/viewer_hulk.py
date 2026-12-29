"""Self-contained, same-camera comparison. No emulator automation."""
import json
from display import RASTER, WORK, PKG, read, sheet


def generate(out,actor):
    baseline=WORK/('H04' if 'palms' in actor else 'H01')/'actor.json'
    if baseline.exists() and out.name!='H01':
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
            sheet([actor],rows,out/f'poses-{i}.png',columns=7,w=175,h=169,scale=.117 if i==21 else .139)
    if 'NSP_GROUND' in clips:
        sheet([actor],[(0,k,t,a) for k in ('NSP_GROUND','USP_AIR','DSP_GROUND','DSP_AIR')
             for t,a in [(5,-75),(10,-39),(16,-90),(16,0),(22,-90)]],out/'specials.png',5,275,254,.185)


def player(path,before,actor,labels,initial='IDLE'):
    meta=dict(actors=[before,actor],width=452,height=408,ground=373,scale=.307,labels=labels)
    template=RASTER.parents[1]/'hulk/view.html'
    from display import raster
    html=template.read_text(encoding='utf8').replace('/*RASTER*/',raster(path.parent))
    if initial!='IDLE':
        html=html.replace(":'IDLE');request",":'"+initial+"');request").replace("names.length-1","names.length")
    path.write_text(html.replace('/*DATA*/',json.dumps(meta,separators=(',',':'))),encoding='utf8')


def thunder_page(out):
    """Show both actual exports and play the two decoded H05 cues once."""
    import io
    import wave
    import numpy as np
    from display import raster,encode
    from smashremix_extra.audio.vadpcm import decode_aifc
    package=out/'package'
    keys=('NSP_GROUND','NSP_AIR')
    clips=read(package/'animation_sources.json')
    markers=clips[keys[0]]['markers']
    assert markers==clips[keys[1]]['markers']
    track=np.zeros(16000)
    for name,key in [('effort','CALL'),('clap','CONTACT')]:
        pcm,rate=decode_aifc((package/'sounds'/(name+'.aifc')).read_bytes())
        assert rate==16000
        i=round(markers[key]*rate/60)
        track[i:i+len(pcm)]+=pcm
    wav=io.BytesIO()
    with wave.open(wav,'wb') as f:
        f.setparams((1,2,rate,0,'NONE',''))
        f.writeframes((track*min(1,31500/np.abs(track).max())).astype('<i2').tobytes())
    actors=[read(p/'actor.json') for p in (WORK/'H04',out)]
    for a in actors:
        a['clips']={k:a['clips'][k] for k in keys}
    meta=dict(actors=actors,width=472,height=435,ground=414,scale=.339,markers=markers,
              wav='data:audio/wav;base64,'+encode(wav.getvalue()))
    template=(RASTER.parents[1]/'hulk/thunder.html').read_text(encoding='utf8')
    html=template.replace('/*RASTER*/',raster(out)).replace('/*VERSION*/',out.name)
    (out/'thunderclap.html').write_text(html.replace('/*DATA*/',json.dumps(meta,separators=(',',':'))),
                                        encoding='utf8')
    return actors


def thunder(out):
    actors=thunder_page(out)
    for k,side in [('NSP_GROUND',-90),('NSP_AIR',90)]:
        sheet(actors,[(i,k,t,a) for a in (side,-30) for i in (0,1)
                      for t in (9,14,16,20,25)],out/(k+'.png'),5,244,259,.19)
