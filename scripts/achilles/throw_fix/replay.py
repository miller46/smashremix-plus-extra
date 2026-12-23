"""Replay the saved A09 hold on the compiled ROM. No emulator input or process access."""
from repair import *
import hashlib,struct,os
sys.path.insert(0,str(HERE.parents[2]/'tests'))
from test_achilles_signatures import AchillesMips
from test_scorpion_special_runtime import ScorpionRom
from scripts.scorpion.native_spear_fpu_v1 import NativeSpearFpu
from blitz_mips import STACK,symbols

SNAP='4b8b41597568733287a02104ab89f062687860534556eb21aef8faeea813fde5'
OLD=PREVIOUS/'A09'
PATCH=0x8059fb70
class Recursion(Exception):pass

class Player(NativeSpearFpu,AchillesMips):
    def ordinary(self,pc):
        if pc==0x800e6f24:
            actor,action=self.r[4:6]
            self.requests.append([self.tick,hex(actor),hex(action),hex(self.r[29]),hex(self.r[31])])
            if actor==self.actor and action in (0xa9,0xaa):
                self.throws.append(self.r[29])
                if len(self.throws)==3:raise Recursion()
        if pc==0x80140ee4:
            self.damage.append((self.tick,self.r[6]))
        super().ordinary(pc)

def replay(folder,old,ram,back=True):
    receipt=read(folder/'build.json')
    path=folder/'ssb64asm_extra.z64'
    assert digest(path)==receipt['sha256']
    rom=ScorpionRom(path)
    labels=symbols(folder/'symbols.log')
    assert rom.word(PATCH)==(0xac8809d8 if old else 0xac8809dc)
    c=Player(rom)
    c.map(0x80000000,ram)
    # Overlay the actual compiled callback bytes, preserving dynamic game data.
    bind=labels['AchillesGrabs.on_action_changed_']
    c.map(bind,rom.block(bind,0x90))
    o=c.actor=c.read(0x800466fc)
    v=c.read(o+4)
    p,q=c.read(o+0x84),c.read(v+0x84)
    assert (c.read(p+8),c.read(q+8))==(int(receipt['id'],16),0xa)
    assert (c.read(p+0x24),c.read(q+0x24))==(0xa8,0xac)
    assert (c.read(p+0x840),c.read(q+0x844))==(v,o)
    assert (c.read(p+0x44),c.read(p+0x1c2,1),c.read(p+0x1c4,1))==(0xffffffff,80,0)
    assert (c.read(p+0x9d8),c.read(p+0x9dc))==(labels['AchillesGrabs.wait_interrupt_'],0x80149fcc)
    c.tick=0
    c.throws,c.requests,c.damage=[],[],[]
    loads=[]
    def dma(x):
        pos,dest,n=x.r[5:8]
        assert x.read(x.r[29]+16)==0 and 0<=pos<len(rom.data)-n and n<0x10000
        assert 0x80000000<=dest<=0x80800000-n
        block,off=x.region(dest,n)
        block[off:off+n]=rom.data[pos:pos+n]
        loads.append([x.tick,hex(pos),hex(dest),n])
    c.traps[0x80002a90]=dma
    c.traps[0x800269c0]=lambda cpu:cpu.r.__setitem__(2,0)
    c.traps[0x800eabdc]=lambda cpu:cpu.r.__setitem__(2,0)
    # Nine saved ThrowB requests before the exhausted hold timer selected ThrowF.
    # The interrupt decrements the timer before testing input.
    c.write(p+0xb18,10)
    if not back:c.write(p+0x1c2,-80,1)
    # Replay the actual callback-table stores in SetStatus for GrabWait.
    row=0x80128dd8+20*0xa8
    c.r[16],c.r[17],c.r[24]=row,p,c.read(row+4)
    c.run(0x800e7a34,stop_at=0x800e7aa4)
    assert (c.read(p+0x9d8),c.read(p+0x9dc))==(0,0x80149fcc)
    c.r[5]=0xa8
    c.run(bind,a0=p)
    result=dict(sha256=receipt['sha256'],interrupt=hex(c.read(p+0x9dc)),exit=hex(c.read(p+0x9d8)),
                requests=c.requests,loads=loads,damage=c.damage,back=back)
    c.r[6]=p
    c.write(STACK+0x20,o)
    try:
        # Native input dispatch -> wait -> throw choice -> SetStatus, including
        # the outgoing callback at 0x800E6F78 and actual joint/animation loads.
        c.run(0x800e19a8,stop_at=0x800e19c0,limit=300000)
    except Recursion:
        assert old and c.read(p+0x24)==0xa8
        assert [a-b for a,b in zip(c.throws,c.throws[1:])]==[0x120,0x120]
        assert all(r[2:3]==[hex(0xaa if back else 0xa9)] and r[4]=='0x8014a2b8' for r in c.requests)
        result['recursive']=True
        print('A09 stack recursion before status write',c.requests,flush=True)
        return result
    assert not old and len(c.throws)==1
    expected=0xaa if back else 0xa9
    assert c.read(p+0x24)==expected and c.read(q+0x24)==0xba
    assert c.read(p+0x95c) and c.read(p+0x9d4)==labels['AchillesGrabs.throw_main_']
    assert c.read(p+0x9d8)==c.read(p+0x9dc)==0
    result['recursive']=False
    print('A10 loaded Achilles and Jigglypuff',c.requests,loads,flush=True)
    signals=[]
    try:
        for tick in range(1,33):
            c.tick=tick+1
            c.run(0x800e0830,a0=o,limit=200000)
            if c.read(q+0x844):
                c.run(0x800e0830,a0=v,limit=200000)
                c.run(c.read(q+0x9e0),a0=v,limit=200000)
            if c.read(p+0x184):signals.append((c.tick,c.read(p+0x184)))
            c.run(c.read(p+0x9d4),a0=o,limit=400000)
            if c.read(p+0x24)!=expected:break
    except Exception:
        print('tick',c.tick,'pc',hex(c.pc),'ra',hex(c.r[31]),'statuses',c.requests,'damage',c.damage,'signals',signals,flush=True)
        raise
    result.update(signals=signals,exit_status=hex(c.read(p+0x24)),victim=hex(c.read(q+0x24)),percent=c.read(q+0x2c))
    print('result',result,flush=True)
    assert c.read(p+0x24)==0xa and c.read(q+0x24) not in (0xab,0xac,0xb9,0xba,0xbb)
    assert (c.read(p+0x840),c.read(q+0x844),c.read(p+0x184))==(0,0,0)
    assert signals==([(12,2)] if back else [(9,1)])
    assert c.damage==([(12,14)] if back else [(9,11)])
    assert result['percent']==(14 if back else 11) and len(c.throws)==1
    # Request another grab through the native entry, and advance it until
    # the search box opens. No second opponent contact is manufactured.
    c.tick+=1
    c.run(0x80149ba8,a0=o,limit=300000)
    assert c.read(p+0x24)==0xa6 and c.read(p+0x9d8)==0
    for t in range(1,5):
        if t>1:
            c.tick+=1
            c.run(0x800e0830,a0=o,limit=200000)
        c.run(c.read(p+0x9d4),a0=o,limit=200000)
        assert bool(c.read(p+0x294))==(t==4)
    assert c.read(p+0x83c)==labels['AchillesGrabs.capture_'] and not c.read(p+0x840)
    assert len(c.damage)==1 and len(c.throws)==1
    result['next_grab_search_tick']=t
    print('Next native grab reached search at',t,flush=True)
    return result

def main():
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    ram=(OUT/('guest-'+SNAP[:10]+'.bin')).read_bytes()
    assert hashlib.sha256(ram).hexdigest()==SNAP
    def word(a):return struct.unpack_from('>I',ram,a-0x80000000)[0]
    def count(a):return ram.count(struct.pack('>I',a))
    assert word(PATCH)==0xac8809d8
    # Global.current_screen and stage byte of the active match.
    assert word(0x800a4ad0)>>24==0x36
    assert (word(word(0x800a50e8))>>16)&255==4
    assert ram[0x59fb1c:0x5a00e0]==ScorpionRom(OLD/'ssb64asm_extra.z64').block(0x8059fb1c,0x5a00e0-0x59fb1c)
    returns=[word(0x80043b14-0x120*i+0x78) for i in range(10)]
    assert returns==[0xaa]*9+[0xa9]
    evidence=dict(snapshot=SNAP,screen='Training Mode',stage='Hyrule Castle',opponent='Jigglypuff',
                  wait_returns=count(0x8059fee0),status_returns=count(0x800e6f8c),
                  first_ten=returns,secondary_fault=[hex(word(0x8009da08+i)) for i in (0x11c,0x120,0x124)])
    print('Saved A09 state',evidence,flush=True)
    # The overflow reached the game's exception text, even replacing bytes
    # of the TLB diagnostic string with pointers from this specific throw.
    with (OLD/'ssb64asm_extra.z64').open('rb') as f:
        f.seek(0x8003e440-0x7ffff400)
        assert f.read(21)==b'TLB exception on load'
    assert word(0x8003e440)==0x8028b2f0 and word(0x8003e44c)==0x800e6f8c
    evidence['overwritten_exception_text']='0x8003E440'
    dest=OUT/sys.argv[1]
    runs=[replay(folder,old,ram,back) for folder,old in [(OLD,True),(dest,False)] for back in (True,False)]
    save(dest/'hold-replay.json',dict(evidence=evidence,runs=runs,live_retest=False))

if __name__=='__main__': main()
