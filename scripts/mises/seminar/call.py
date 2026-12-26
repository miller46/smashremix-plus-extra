"""Assemble the two-syllable name call from the local roster announcer's phonemes."""
from stage import ROOT,HOME
from smashremix_extra.audio import vadpcm
import numpy as np
def take(k):
    x,r=vadpcm.decode_aifc((ROOT/f'smashremix/src/{k}/sounds/ANNOUNCER.aifc').read_bytes())
    assert r==16000
    return np.array(x,float)
def join(a,b,len_=240):
    u=np.linspace(0,1,len_)
    return np.r_[a[:-len_],a[-len_:]*(1-u)+b[:len_]*u,b[len_:]]
def name(pkg):
    m,p,b,l=map(take,['Mewtwo','Peach','Bowser','Lucas'])
    y=join(join(join(m[:1750],p[1600:5640]),b[6830:7900],150),l[6310:19000],180)
    y[-3200:]*=np.linspace(1,0,3200)
    y=np.rint(y*26600/max(abs(y))).astype(int).tolist()
    data=vadpcm.encode(y+[0]*(-len(y)%16),16000)
    (pkg/'sounds').mkdir(exist_ok=True)
    (pkg/'sounds/announcer.aifc').write_bytes(data)
    vadpcm.write_wav(pkg.parent/'call.wav',*vadpcm.decode_aifc(data))
if __name__=='__main__':
    import sys
    name(HOME/sys.argv[1]/'Mises')
