"""Review P8b and the current build using actual export geometry at one fixed scale."""
from scripts.rodman.foundation import review as R
from scripts.rodman.finish import pipeline
from PIL import Image,ImageDraw
from pathlib import Path
import json
OLD=pipeline.FINAL
HERE=Path(__file__).resolve().parent
def make(out,a,checks):
    pkg=out/'Rodman'
    # P8b's body-only tables for native root slots not changed in this pass.
    before=R.D/'P8b/bodies'
    original=R.avatar(OLD,bodies=before)[0]
    actors=[original,a,R.avatar(OLD,True)[0],R.avatar(pkg,True)[0]]
    pipeline.write(out/'motion.json',checks)
    data=dict(actors=actors,width=440,height=404,ground=359,scale=.39)
    (out/'actors.json').write_text(json.dumps(data,separators=(',',':')))
    def board(stem,rows,old=False,w=200,h=248,s=.263):
        shots=[]
        for k,angle,times in rows:
            for side in ([0,1] if old else [1]):
                clip=actors[side]['clips'][k]
                release=20 if k.startswith('DUNK') else 12 if k.startswith('PASS') else (
                    (30 if side==0 else 19) if k.startswith('BOXOUT') else 0)
                for tick in times:
                    if k=='MENU_SELECTED' and side==1:tick=round(tick*(clip['n']-1)/48)
                    tick=min(tick,clip['n']-1)
                    shots.append([side+(2 if 2<=tick<release else 0),k,tick,angle])
        cols=len(rows[0][2])
        canvas=Image.new('RGB',(w*cols,h*(len(shots)//cols)))
        d=ImageDraw.Draw(canvas)
        for i,(shot,frame) in enumerate(zip(shots,R.render(actors,shots,w,h,s,h-21))):
            x,y=i%cols*w,i//cols*h
            canvas.paste(frame,(x,y))
            j,k,t,angle=shot
            d.text((x+7,y+5),f"{out.name if j%2 else 'P8b'}   {k}   {t}",fill='#cbf58b' if j%2 else '#a8b7cb')
        canvas.save(out/(stem+'.png'))
    board('slam',[('BOXOUT_GROUND',-67,[4,9,12,16,18,26]),('BOXOUT_AIR',-50,[7,10,14,17,22,29])],True)
    board('grip',[('PASS_GROUND',-36,[3,6,9,11,12]),('DUNK_AIR',-72,[5,10,16,19,20])],True)
    board('jab',[(k,-61,t) for k,t in [('JAB_1',[0,3,5,7,11]),('JAB_2',[2,5,7,9,12]),('JAB_3',[4,8,10,12,18])]],True,178,212,.231)
    board('flight',[(k,-67,[0,7,12,17,24]) for k in ['JUMP_F','JUMP_B','AIR_JUMP_F','AIR_JUMP_B','FALL','FALL_AERIAL','FALL_SPECIAL']],False,182,211,.229)
    board('landing',[(k,-52,[0,2,4,8,11]) for k in ['LANDING_LIGHT','LANDING_HEAVY','LANDING_SPECIAL']])
    board('fall',[(k,-71,[0,6,11,15,21]) for k in ['JUMP_F','FALL','FALL_SPECIAL']],True,180,208,.228)
    board('release',[(k,-72,[0,5,8,11,12,18]) for k in ['PASS_AIR','PASS_GROUND']]+
            [(k,-68,[5,12,17,19,22,31]) for k in ['DUNK_GROUND','DUNK_AIR']])
    board('paint',[(k,-60,[3,7,11,15,20]) for k in ['DASH_ATTACK','FSMASH','USMASH','DSMASH']])
    board('air',[(k,-68,[3,6,9,12,18]) for k in ['NAIR','FAIR','BAIR','UAIR','DAIR']])
    board('selection',[('MENU_SELECTED',-10,[0,5,12,21,29,37])],True)
    board('strips',[(k,-67,[1,4,7,10,14]) for k in ['FTILT_HIGH','FTILT','FTILT_LOW','UTILT','DTILT']])
    board('rimwork',[(k,-71,[1,4,7,10]) for k in ['NAIR','BAIR','DASH_ATTACK','USMASH']],True,167,203,.224)
    plate=Image.new('RGB',(620,223),'#151f2b')
    d=ImageDraw.Draw(plate)
    for row,(name,src) in enumerate([('P8b',OLD), (out.name,pkg)]):
        pic=Image.open(src/'nameplate.png').convert('RGBA')
        assert pic.size==(72,16)
        for i,z in enumerate([1,5]):
            im=pic.resize((72*z,16*z),Image.Resampling.NEAREST)
            plate.paste(im,(93 if i==0 else 226,(43 if not i else 13)+108*row),im)
        d.text((20,42+108*row),name,fill='white')
    plate.save(out/'lettering.png')
    print(out,len(checks),'motion checks',flush=True)

def publish(out):
    from scripts.rodman.finish.publish import publish as player
    import wave
    import numpy as np
    from smashremix_extra.audio import vadpcm
    for file in (out/'Rodman/sounds').glob('*.aifc'):
        samples,sr=vadpcm.decode_aifc(file.read_bytes())
        with wave.open(str(out/(file.stem+'.wav')),'wb') as f:
            f.setparams((1,2,sr,0,'NONE',''))
            f.writeframes(np.asarray(samples,dtype='<i2').tobytes())
    player(out)
