"""Render the CSS portrait and a CI4 stock at their actual display sizes."""
from review import *
from scripts.zangief.identity import write_identity
def export_voice(pkg):
    import wave
    from smashremix_extra.audio import vadpcm
    folder=pkg/'sounds';folder.mkdir(exist_ok=True)
    # The matched package carries final samples. Optional regeneration
    # uses the complete, locally saved dry recording.
    src=D/'music-30s-df6ef43e2f8c.wav'
    if not src.exists():
        if not any(folder.glob('*.aifc')):
            import shutil
            sounds=ROOT/'extra_characters/_ZangiefCyclone/Zangief/sounds'
            for path in sounds.glob('*.aifc'):shutil.copyfile(path,folder/path.name)
        assert len(list(folder.glob('*.aifc')))==6
        return
    with wave.open(str(src)) as f:
        rate=f.getframerate()
        assert f.getsampwidth()==2
        x=np.frombuffer(f.readframes(10*rate),'<i2').reshape(-1,f.getnchannels()).mean(axis=1)
    for k,a,b in [('effort',0,1),('heave',1,2.2),('roar',2.2,3.88),('hurt',3.88,5),('laugh',5,7.34),('dare',7.34,9.5)]:
        y=x[int(a*rate):int(b*rate)]
        lo,hi=np.flatnonzero(abs(y)>max(abs(y))*.016)[[0,-1]]
        y=y[max(0,lo-int(.016*rate)):hi+int(.068*rate)]
        assert rate==48000
        y=np.convolve(y,np.hamming(7),'same')[::3]
        y=y*(23500/max(abs(y)));y[:66]*=np.linspace(0,1,66);y[-72:]*=np.linspace(1,0,72)
        data=np.rint(y).astype(int).tolist()
        encoded=vadpcm.encode(data+[0]*(-len(data)%16),16000)
        decoded,hz=vadpcm.decode_aifc(encoded)
        assert hz==16000 and max(map(abs,decoded))<32767
        (folder/(k+'.aifc')).write_bytes(encoded)
        vadpcm.write_wav(pkg.parent/(k+'.wav'),decoded,hz)
        print(k,len(decoded),hz)
def card(v):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    out=D/v;pkg=out/'Zangief'
    export_voice(pkg)
    a=actor(pkg,['MENU_WAIT'])
    im=render([a],[[0,'MENU_WAIT',0,-19]],768,960,.99)[0]
    arr=np.asarray(im);m=(arr!=arr[:,:1]).any(axis=-1);m[923:]=False
    top=np.nonzero(m)[0].min()
    x,y=388,int(top)-9
    art=im.crop((x-146,y,x+146,y+292))
    art.save(out/'face.png');write_identity(out/'face.png',pkg)
    cols=['00000000','281619ff','652920ff','ac4b32ff','e78c59ff','ffcf91ff','fff2cdff','b91821ff']
    icon=Image.new('RGBA',(8,10))
    for y,line in enumerate(['00011000','00121100','01455410','14455441','15253251','14655641','02322320','01444410','07122170','00777700']):
        for x,i in enumerate(line):icon.putpixel((x,y),tuple(bytes.fromhex(cols[int(i)])))
    icon.save(pkg/'stock_icon_0.png')
if __name__=='__main__':card(sys.argv[1])
