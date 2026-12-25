"""Isolated Sound originals preserved with their paired DAT files under OUT."""
from body import *
from smashremix_extra.audio import vadpcm
import wave
lease()
def cut(pattern,a,b,peak,stem):
    path=next(OUT.glob(pattern))
    assert path.with_suffix('.dat').exists()
    with wave.open(str(path)) as w:
        assert w.getframerate()==48000 and w.getnchannels()==2
        x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,6).mean(1)
    x=x[round(16000*a):round(16000*b)].copy()
    if stem=='ko':
        # Slow the falling half of the roar and let the breath trail off.
        x=np.interp(np.arange(0,len(x),.76),np.arange(len(x)),x)
    x-=x.mean()
    x*=peak/max(abs(x))
    x[:100]*=np.linspace(0,1,100);x[-840:]*=np.linspace(1,0,840)
    if stem=='announcer':
        data=vadpcm.encode(np.pad(np.rint(x).astype(int),(0,-len(x)%16)).tolist(),16000)
        (PKG/'sounds/announcer.aifc').write_bytes(data)
        x=vadpcm.decode_aifc(data)[0]
    dest=(PKG/'sounds' if stem!='announcer' else OUT)/(stem+'.wav')
    with wave.open(str(dest),'wb') as w:
        w.setparams((1,2,16000,0,'NONE',''));w.writeframes(np.array(x).astype('<i2').tobytes())
cut('music-7.5s-*.wav',.1,1.83,24500,'announcer')
cut('music-8s-*.wav',.91,2.05,21000,'ko')
cut('music-8s-*.wav',.38,1.75,19600,'roar')
cut('music-1.4s-*.wav',.05,1.22,22300,'rage')
cut('music-1.6s-*.wav',0,1.3,22700,'beam')
cut('music-1.6s-*.wav',.1,.75,21100,'surge')
