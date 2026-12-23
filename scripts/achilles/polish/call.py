"""Edit the supplied Remix announcer recordings into Αχιλλέας /a.çiˈle.as/."""
import io,os,sys,hashlib,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from smashremix_extra.audio import vadpcm
OUT=ROOT/'artifacts/achilles/redesign/polish'
SOURCE=ROOT/'smashremix/src'
RATE=16000
H='1p/sounds/HYLIAN_HEROES'
# Half-open PCM cuts, overlap width, relative level, playback ratio.
# The stress peak holds the open E for a second short segment of the same call.
CUTS=[
 ('Marina',9500,12210,0,.77,1.04),
 (H,11650,14250,1050,.82,1.01),
 (H,4210,6480,872,.83,.96),
 ('Ebi',680,2560,670,1.12,.99),
 ('Ebi',840,2440,675,1.1,1.03),
 ('Marina',9470,12980,719,.83,1.04),
 ('Lucas',8030,16830,748,.91,1.03)]
sha=lambda b:hashlib.sha256(b).hexdigest()

def make():
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    files={}
    def source(k):
        rel=k if '/' in k else k+'/sounds/ANNOUNCER'
        data=(SOURCE/(rel+'.aifc')).read_bytes()
        assert data==(OUT/'workspace/smashremix/src'/(rel+'.aifc')).read_bytes()
        files[rel+'.aifc']=sha(data)
        a,sr=vadpcm.decode_aifc(data)
        assert sr==RATE
        return np.array(a,dtype=float)
    y=np.zeros(0)
    for key,a,b,c,g,r in CUTS:
        p=source(key)[a:b]*g
        x=np.interp(np.arange(0,len(p),r),np.arange(len(p)),p)
        if not c:y=x
        else:
            w=.5-.5*np.cos(np.linspace(0,np.pi,c))
            y=np.r_[y[:-c],y[-c:]*(1-w)+x[:c]*w,x[c:]]
    y[:200]*=np.linspace(0,1,200)
    y[-1100:]*=np.linspace(1,0,1100)
    # A soft air component over "hi" articulates the palatal chi.
    start=round((CUTS[0][2]-CUTS[0][1])/CUTS[0][-1])-1100
    y[start:start+1930]+=source('Sheik')[1250:3180]*np.hanning(1930)*.71
    mix=y.copy()
    for delay,gain in [(558,.11),(922,.07),(1611,.07),(2600,.04)]:
        mix[delay:]+=y[:-delay]*gain
    mix-=mix.mean()
    mix[-540:]*=np.linspace(1,0,540)
    pcm=np.rint(mix*27000/np.max(abs(mix))).astype(int).tolist()
    pcm.extend([0]*(-len(pcm)%16))
    packed=vadpcm.encode(pcm,RATE)
    audio,sr=vadpcm.decode_aifc(packed)
    peak=max(map(abs,audio))
    rms=float(np.std(audio))
    assert peak<32767 and sr==RATE and len(audio)==len(pcm) and 1000<rms<10000
    (OUT/'announcer.aifc').write_bytes(packed)
    vadpcm.write_wav(OUT/'edit.wav',pcm,RATE)
    vadpcm.write_wav(OUT/'Achilleas.wav',audio,RATE)
    report=dict(text='Αχιλλέας',ipa='a.çiˈle.as',source_bank=files,edits=CUTS,
            palatal_air=['Sheik',1250,3180,start,.71],rate=sr,samples=len(audio),
            seconds=len(audio)/sr,peak=peak,rms=rms,sha256=sha(packed))
    (OUT/'call.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print('Packed',len(packed),len(audio)/sr,peak,round(rms))
if __name__=='__main__':make()
