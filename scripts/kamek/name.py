"""Assemble the name call from existing Remix announcer syllables."""
from body import *
from smashremix_extra.audio import vadpcm
import wave
def source(s):
    path=ROOT/'smashremix/src'/s/'sounds/ANNOUNCER.aifc'
    if s=='Metal':path=ROOT/'smashremix/src/1p/sounds/METAL_MARIO_BROTHERS.aifc'
    pcm,rate=vadpcm.decode_aifc(path.read_bytes())
    assert rate==16000
    return np.array(pcm,dtype=float)
def listen(path,y):
    with wave.open(str(path),'wb') as f:
        f.setparams((1,2,16000,0,'NONE',''));f.writeframes(y.astype('<i2').tobytes())
def edit(cuts):
    y=np.zeros(0)
    for key,left,right,gain,overlap,rate in cuts:
        a=source(key)[left:right]*gain
        a=np.interp(np.arange(0,len(a),rate),np.arange(len(a)),a)
        if overlap:
            fade=np.linspace(0,1,overlap)
            y=np.r_[y[:-overlap],y[-overlap:]*(1-fade)+a[:overlap]*fade,a[overlap:]]
        else:y=np.r_[y,a]
    y[:140]*=np.linspace(0,1,140);y[-1040:]*=np.linspace(1,0,1040)
    y-=np.mean(y)
    y*=24600/max(abs(y))
    pcm=np.pad(np.rint(y).astype(int),(0,-len(y)%16)).tolist()
    data=vadpcm.encode(pcm,16000)
    actual,sr=vadpcm.decode_aifc(data)
    assert max(map(abs,actual))<32767
    return data,np.array(actual)
# Stop from Lucas, stressed vowel from Falco, ME of Metal and Sonic's final K.
cuts=[('Lucas',5550,6370,1.,0,1.),('Falco',1890,4530,.96,255,.84),
      ('Metal',110,3560,1.05,1110,.98),('Sonic',7870,17050,1.02,390,1.)]
if __name__=='__main__':
    lease()
    data,call=edit(cuts)
    listen(OUT/'call.wav',call)
    (OUT/'announcer.aifc').write_bytes(data)
    clips=[]
    for k in ('Metal','Falco','Sonic','Lucas'):
        x=source(k)
        print(k,len(x),''.join(' .-+*#@'[min(6,int(np.std(x[i:i+400])/1110))] for i in range(0,len(x),400)))
        clips.extend([x,np.zeros(2500)])
    listen(OUT/'phonemes.wav',np.concatenate(clips))
