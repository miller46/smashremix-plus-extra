"""Exercise the native body player. Sample the opponent in a mirror match."""
from clinic import *
import numpy as np,struct
from SSB import SSBtbl,N64
sys.path.insert(0,str(ROOT/'tests'))
from scripts.scorpion import air_native_checks as N
from blitz_mips import symbols

class Player(N.NativeAirChecks):
    def label(self,name,scope=''):
        assert name=='epochs'
        return 0x81760000 # unused effect storage in the common fixture

    def binding(self,slot,action=None):
        i=self.rom.word(0x80128dd8+20*action)>>22
        params=self.rom.word(self.struct+0x64)+12*i
        f,cmd,flags=(self.rom.word(params+j) for j in (0,4,8))
        print(slot,hex(action),i,hex(f),hex(flags),flush=True)
        assert i!=0x3fe
        # Commands are exercised separately by verify_grips. Isolate the joint player.
        return dict(action=action,index=i,binary=bytes(self.table[f].extract('data')),
                    command=0x80000000,flags=flags)

    def sample(self,slot,action,n):
        c=self.fixture(-1)
        self.load(c,slot,action=action)
        frames=[]
        for t in range(n+1):
            if t:self.advance(c)
            frames.append(self.world(c,False))
        return np.array(frames)[:,:,:3,:]

def reader(folder):
    a=Player()
    rom=folder/'ssb64asm_extra.z64'
    assert digest(rom)==read(folder/'build.json')['sha256']
    a.rom=N.MotionRom(rom)
    a.labels=symbols(folder/'symbols.log')
    a.struct=a.labels['Character.DRMUNDO_character_struct']
    im=a.rom
    a.table=SSBtbl.fromROM(N64(im.data))
    a.own_id=im.fighter_id(a.struct)
    a.profile=read(SRC/'profile.json')
    a.attrs=im.word(a.struct+0x60)
    a.main,a.motion,a.model=[bytes(a.table[im.word(a.struct+i)].extract('data')) for i in (0,4,12)]
    a.size=struct.unpack_from('>f',a.main,a.attrs)[0]
    return a

if __name__=='__main__':
    d=dest()
    folder=LAST/'M07b' if 'baseline' in sys.argv else d
    player=reader(folder)
    actions=[('PULL',0xab,18),('HOLD',0xac,60),('THROWN',0xba,22)]
    frames={}
    for name,action,n in actions:
        i=player.rom.word(0x80128dd8+20*action)>>22
        if i==0x3fe:
            print('Native holds prior pose',name)
            continue
        p=player.sample(name,action,n)
        print(name,p[[0,-1],1,:,3])
        frames[name]=p.round(6).tolist()
    save(d/'partner.json',dict(frames=frames,sha256=digest(folder/'ssb64asm_extra.z64')))
