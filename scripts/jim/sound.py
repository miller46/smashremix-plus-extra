"""Convert the three original local Sound takes to the roster's mono 16 kHz bank."""
import sys
import wave
import numpy as np
from source import ROOT, PKG, WORK, sha, write
sys.path.insert(0,str(ROOT))
from scripts.blitz.finish_audio import encode
from smashremix_extra.audio import vadpcm


def master():
    dest=PKG/'sounds'
    dest.mkdir(exist_ok=True)
    report={}
    for name,take,begin,end,speed,level in [
            ('announcer','music-2.1s-18b385a258bb.wav',.07,1.84,1.,26100),
            ('zap','music-2s-5ca48088807f.wav',.102,.438,1.66,15800),
            ('crack','music-0.9s-f8692b85fbd9.wav',.110,.48,1.,24200)]:
        with wave.open(str(WORK/take)) as w:
            assert (w.getnchannels(),w.getsampwidth(),w.getframerate())==(2,2,48000)
            raw=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,6).mean(1)
        x=raw[round(16000*begin):round(16000*end)]
        if name=='announcer':
            x=np.r_[x[:5350],x[7380:16600],x[17700:]]
        x=np.interp(np.arange(0,len(x),speed),np.arange(len(x)),x)
        x[:32]*=np.linspace(0,1,32)
        x[-256:]*=np.linspace(1,0,256)
        path=dest/(name+'.aifc')
        path.write_bytes(encode(x,level))
        data,rate=vadpcm.decode_aifc(path.read_bytes())
        assert rate==16000
        with wave.open(str(WORK/(name+'.wav')),'wb') as f:
            f.setparams((1,2,16000,0,'NONE',''))
            f.writeframes(np.array(data,dtype='<i2').tobytes())
        report[name]=dict(source='Sound, original synthetic '+('spoken name' if name=='announcer' else 'effect'),
                          take=sha(WORK/take),seconds=len(data)/rate,sha256=sha(path))
    write(PKG/'sound.json',report)


if __name__=='__main__':master()
