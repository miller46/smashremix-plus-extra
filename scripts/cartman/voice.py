"""Trim the original Sound takes and encode short non-looping 16 kHz cues."""
import numpy as np
import wave
from source import WORK, PKG, write, sha
from scripts.blitz.finish_audio import encode
from smashremix_extra.audio.vadpcm import decode_aifc


def install():
    sounds=PKG/'sounds'
    sounds.mkdir(exist_ok=True)
    result={}
    preview=[]
    for name,pattern,start,stop,peak in [
            ('effort','*-30s-*.wav',2.58,3.36,17100),('hurt','*-30s-*.wav',1.48,2.24,19000),
            ('beefcake','*-30s-*.wav',.01,1.26,23500),('authority','*-30s-*.wav',3.54,5.86,23000)]:
        origin=next(WORK.glob(pattern))
        with wave.open(str(origin),'rb') as f:
            assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(48000,2,2)
            f.setpos(round(start*48000))
            x=np.frombuffer(f.readframes(round((stop-start)*48000)),'<i2').reshape(-1,6).mean(1)
        # Speed up and raise the new dry lines together for a bratty squeak.
        x=np.interp(np.arange(0,len(x),1.27),np.arange(len(x)),x)
        x[:80]*=np.linspace(0,1,80)
        x[-240:]*=np.linspace(1,0,240)
        data=encode(x,peak)
        path=sounds/(name+'.aifc')
        path.write_bytes(data)
        pcm,rate=decode_aifc(data)
        assert rate==16000 and len(pcm)>=len(x)-16 and max(map(abs,pcm))<32767
        result[name]=dict(provider='OpenAI Sound',source='synthetic speech',speed=1.27,
            original_sha256=sha(origin),start=start,stop=stop,sample_rate=rate,sha256=sha(path))
        preview.extend(pcm)
        preview.extend([0]*3200)
    write(PKG/'audio.json',result)
    with wave.open(str(WORK/'decoded.wav'),'wb') as f:
        f.setparams((1,2,16000,0,'NONE',''))
        f.writeframes(np.asarray(preview,dtype='<i2').tobytes())
