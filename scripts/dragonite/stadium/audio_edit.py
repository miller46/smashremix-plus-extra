"""Edit the two existing roster calls, then cut the isolated Sound effects."""
from body import *
from smashremix_extra.audio import vadpcm
import wave
def pcm(path):
    x,rate=vadpcm.decode_aifc(path.read_bytes())
    assert rate==16000
    return np.array(x,float)
def save(path,clip):
    with wave.open(str(path),'wb') as f:
        f.setparams((1,2,16000,0,'NONE',''))
        f.writeframes(clip.astype('<i2').tobytes())
def trim(x,level):
    x=x.copy();x-=x.mean()
    x*=level/max(abs(x))
    x[:100]*=np.linspace(0,1,100);x[-430:]*=np.linspace(1,0,430)
    return x
def preview(x,name):
    print(name,len(x),''.join(' .:=-+*#@'[min(8,int(np.std(x[i:i+480])/670))] for i in range(0,len(x),480)))
if __name__=='__main__':
    lease()
    d=pcm(ROOT/'smashremix/src/DragonKing/sounds/ANNOUNCER.aifc')
    m=pcm(ROOT/'extra_characters/MetaKnight/sounds/AnnouncerMeta.aifc')
    fx=next(OUT.glob('music-4.4s-*.wav'),None)
    if fx:
        with wave.open(str(fx),'rb') as f:
            x=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,6).mean(1)
        save(PKG/'sounds/rage.wav',trim(x[3300:22400],25200))
    laser=next(OUT.glob('music-1.4s-*.wav'),None)
    if laser:
        with wave.open(str(laser),'rb') as f:
            x=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,6).mean(1)
        preview(x,'beam');save(PKG/'sounds/beam.wav',trim(x,24100))
    preview(d,'D');preview(m,'M')
    save(OUT/'source.wav',np.r_[d,m])
    x=d[0:9820];y=m[8050:];n=620
    w=np.linspace(0,1,n)
    clip=trim(np.r_[x[:-n],x[-n:]*(1-w)+y[:n]*w,y[n:]],23500)
    data=vadpcm.encode(np.pad(np.rint(clip).astype(int),(0,-len(clip)%16)).tolist(),16000)
    (PKG/'sounds/announcer.aifc').write_bytes(data)
    save(OUT/'call.wav',pcm(PKG/'sounds/announcer.aifc'))
