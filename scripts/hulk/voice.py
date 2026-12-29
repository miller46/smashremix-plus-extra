"""Trim the original Sound takes and encode short non-looping 16 kHz cues."""
import numpy as np
import json
import wave
from source import WORK, PKG, write, sha
from scripts.blitz.finish_audio import encode
from smashremix_extra.audio.vadpcm import decode_aifc


def impact():
    origin,=(WORK/'shout').glob('*-1.5s-*.wav')
    start,stop=.212,.785
    with wave.open(str(origin),'rb') as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(48000,2,2)
        f.setpos(round(48000*start))
        x=np.frombuffer(f.readframes(round(48000*(stop-start))),'<i2').reshape(-1,6).mean(1)
    x[:32]*=np.linspace(0,1,32)
    x[-320:]*=np.linspace(1,0,320)
    path=PKG/'sounds/clap.aifc'
    path.write_bytes(encode(x,26300))
    pcm,rate=decode_aifc(path.read_bytes())
    assert rate==16000 and max(map(abs,pcm))<32767
    assert next(i for i,v in enumerate(pcm) if abs(v)>3000)<160
    data=json.loads((PKG/'audio.json').read_bytes())
    data['clap']=dict(provider='OpenAI Sound',source='handclap effect',original_sha256=sha(origin),
                      start=start,stop=stop,sample_rate=rate,peak=26300,sha256=sha(path))
    write(PKG/'audio.json',data)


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
    impact()
    with wave.open(str(WORK/'decoded.wav'),'wb') as f:
        f.setparams((1,2,16000,0,'NONE',''))
        f.writeframes(np.asarray(preview,dtype='<i2').tobytes())
