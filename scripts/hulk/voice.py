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
            ('effort','*-4.5s-*.wav',.17,.67,19000),('hurt','*-4.5s-*.wav',1.29,2.29,22500),
            ('roar','*-4.5s-*.wav',2.69,4.10,23500),('announcer','*-30s-*.wav',.07,1.28,27500)]:
        origin=next(WORK.glob(pattern))
        with wave.open(str(origin),'rb') as f:
            assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(48000,2,2)
            f.setpos(round(start*48000))
            x=np.frombuffer(f.readframes(round((stop-start)*48000)),'<i2').reshape(-1,6).mean(1)
        x[:80]*=np.linspace(0,1,80)
        x[-240:]*=np.linspace(1,0,240)
        data=encode(x,peak)
        path=sounds/(name+'.aifc')
        path.write_bytes(data)
        pcm,rate=decode_aifc(data)
        assert rate==16000 and len(pcm)>=len(x)-16 and max(map(abs,pcm))<32767
        result[name]=dict(provider='OpenAI Sound',source='synthetic speech' if name=='announcer' else 'monster effects',
            original_sha256=sha(origin),start=start,stop=stop,sample_rate=rate,sha256=sha(path))
        preview.extend(pcm)
        preview.extend([0]*3200)
    write(PKG/'audio.json',result)
    with wave.open(str(WORK/'decoded.wav'),'wb') as f:
        f.setparams((1,2,16000,0,'NONE',''))
        f.writeframes(np.asarray(preview,dtype='<i2').tobytes())
