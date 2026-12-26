"""Menu call edited from the local roster. Two nonmusical court effects at the native rate."""
from pathlib import Path
import wave
import numpy as np
from scripts.blitz.finish_audio import join,roster,encode,vadpcm,ROOT

def rodman():
    samples,sr=vadpcm.decode_aifc((ROOT/'extra_characters/Bomberman/sounds/announcer.aifc').read_bytes())
    last=np.interp(np.arange(0,len(samples)-1,sr/16000),np.arange(len(samples)),samples)[6170:]
    r,d,g=map(roster,['Roy','DrMario','Ganondorf'])
    stem=join(r[:1950],d[860:3300],390)
    stem=join(stem,g[6200:6970],270)
    stem[-140:]*=np.linspace(1,0,140)
    last[:120]*=np.linspace(0,1,120)
    return np.r_[stem,np.zeros(670),last]

def court():
    t=np.arange(4544)/16000
    noise=np.random.default_rng(91).standard_normal(len(t))
    def burst(rate,phase,decay):
        return np.sin(2*np.pi*rate*t+phase)*np.exp(-t/decay)
    ball=(burst(161,1.23, .054)+.52*burst(212,.3,.038)+.19*burst(378,.1,.082)
          +.74*noise*np.exp(-t/.006))*(1-np.exp(-12000*t))
    phase=2*np.pi*(1041*t+109*t*t+2*np.sin(53*t)+.065*np.sin(430*t))
    shoe=(np.sin(phase)+.39*np.sin(phase*2)+noise*.19)
    shoe*=np.exp(-((t-.04)/.024)**2)+.53*np.exp(-((t-.115)/.034)**2)
    return ball+.16*np.roll(ball,631),shoe[:3152]

def sounds(pkg):
    dest=pkg/'sounds'
    dest.mkdir(exist_ok=True)
    for k,x,v in zip(['announcer','bounce','squeak'],[rodman(),*court()],[26900,20500,12300]):
        data=encode(x,v)
        (dest/(k+'.aifc')).write_bytes(data)
        y,rate=vadpcm.decode_aifc(data)
        with wave.open(str(pkg.parent/(k+'.wav')),'wb') as f:
            f.setparams((1,2,rate,0,'NONE',''))
            f.writeframes(np.array(y,'<i2').tobytes())
