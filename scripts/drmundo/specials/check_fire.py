"""Construct a real direct-display weapon; exercise time, records and cleanup."""
import struct
from scripts.drmundo.verify_animation_heap import NativeRom
from tests.blitz_mips import float_word

def constructor(ctx,role,art):
    L=ctx['L']
    W,P,O,F,D=(ctx[k] for k in ('W','P','O','F','D'))
    c=ctx['fixture']()
    c.rom=NativeRom(ctx['OUT']/ctx['sys'].argv[1]/'ssb64asm_extra.z64')
    c.map(0x8018CFF0,struct.pack('>4I',P,0,1,0));c.map(0x80131398,bytes(4))
    c.traps[0x80009968]=lambda cpu:cpu.r.__setitem__(2,W)
    c.traps[0x800EA470]=lambda cpu:cpu.f.__setitem__(0,float_word(1))
    for addr in [0x800EA5BC,0x800EA74C]:c.traps[addr]=lambda cpu:cpu.r.__setitem__(2,0)
    def add(cpu):
        assert cpu.r[4]==W and cpu.r[5]==L[art+'.frame0'] and cpu.read(cpu.r[5])==0xe7000000
        cpu.write(W+0x74,D);cpu.write(D+0x50,cpu.r[5]);cpu.r[2]=D
    c.traps[0x800092D0]=add
    init=c.rom.block(0x800C89BC,0x9c)
    calls=[0x80000000|((w&0x3ffffff)<<2) for w, in struct.iter_unpack('>I',init) if w>>26==3]
    assert len(calls)==1
    for addr in [*calls,0x80009DF4,0x80008188,0x800DF09C,0x80165F60]:c.traps[addr]=lambda cpu:None
    c.r[17]=F;c.r[4:8]=[O,L[role+'.projectile'],O+0xe000,0]
    c.run(0x801655C8,limit=20000)
    assert c.r[2]==W and c.read(P+8)==O and c.read(P+0x14)==55
    assert c.read(P+0x278)==L[role+'.update_']
    return c

def test_fire(ctx):
    L,O,F,W,P,D,TOP=(ctx[k] for k in ('L','O','F','W','P','D','TOP'))
    update=L['MundoFire.update_']
    import json
    effects=json.loads((ctx['PKG']/'source-manifest.json').read_bytes())['specials'].get('effects')
    interval=effects['cost_interval'] if effects else 30
    if effects:assert interval==20 and effects['cost_total']==9
    payments=range(0,180,interval)
    c=constructor(ctx,'MundoFire','MundoFireArt')
    assert c.read(P+0x104)==3 and c.read(P+0x10c)==1 and c.float_at(P+0x128)==336
    assert c.read(P+0x149,1)&128 and not c.read(P+0x148,1)&0x86
    for action in (0xE6,0xE7):
        c=ctx['fixture']()
        c.write(F+0x24,action)
        c.write(0x80046704,0)
        charges=[];sound=[];spawns=[]
        c.traps[L['Character.add_percent_']]=lambda cpu:charges.append((i,cpu.r[4],cpu.r[5]))
        c.traps[L['FGM.play_']]=lambda cpu:sound.append(cpu.r[4])
        def spawn(cpu):
            assert cpu.r[4]==O and cpu.r[5]==L['MundoFire.projectile'] and cpu.r[17]==F
            spawns.append(cpu.float_at(O+0x78))
            cpu.r[2]=W
            cpu.write(P+0x278,update);cpu.write(0x80046704,W)
            cpu.write(P+0x100,1)
        c.traps[0x801655C8]=spawn
        i=0
        for n in (0,1,6,7,7,8,15):
            c.float_at(O+0x78,n);c.run(L['DrMundoSpecials.dosage_main_'],a0=O)
        assert spawns==[7] and sound==[27] and charges==[(0,F,1)]
        c.write(P+0x214,O+0x8000);c.write(P+0x218,0x8E00,2)
        for i in range(1,181):
            c.write(F+0x24,[action,10,16,22,26,0xc0,0xd1,0xe4][i%8])
            c.float_at(TOP+0x1c,-100+i*3);c.float_at(TOP+0x20,12*i)
            if i==5:
                c.write(P+0x21c,O+0x9000);c.write(P+0x220,0x4E00,2)
            c.run(update,a0=W)
            assert c.r[2]==int(i==180)
            if i==180:break
            assert c.read(D+0x50)==L['MundoFireArt.frame'+str(i%12)]
            assert c.float_at(D+0x1c)==-100+i*3 and c.float_at(D+0x20)==12*i+312
            c.run(0x801661E0,a0=W)
            assert bool(c.read(P+0x214))==(i<30),i
            assert bool(c.read(P+0x21c))==(5<=i<34),i
        assert charges==[(t,F,1) for t in payments]
        c.write(P+0x268,100)
        c.run(L['MundoFire.toggle_'],a0=O)
        assert not c.read(P+0x100) and not c.read(P+0x268)
        assert len(charges)==len(payments) and len(spawns)==1
        for act in (0,1,0x25,0x3a,0x98,0xa8,0xeb,0xee):
            c.write(P+0x268,60);c.write(F+0x24,act)
            c.run(update,a0=W);assert c.r[2]==1
        c.write(F+0x24,10)
        for address,size in [(P+0x11,1),(P+0x14,4),(P+8,4),(0x800466fc,4),(F+8,4)]:
            old=c.read(address,size);c.write(address,old+1 if address!=0x800466fc else 0,size)
            c.run(update,a0=W);assert c.r[2]==1
            c.write(address,old,size)
        c.write(0x80046704,0)
        c.traps[0x801655C8]=lambda cpu:cpu.r.__setitem__(2,0)
        c.run(L['MundoFire.toggle_'],a0=O)
        assert len(charges)==len(payments) and len(sound)==1
    # Two owners in the same native lists. Only P2 switches their ring off.
    c=ctx['fixture']()
    delta=0x8000
    c.write(O+4,O+delta)
    c.write(W+4,W+delta)
    costs=[]
    c.traps[L['Character.add_percent_']]=lambda cpu:costs.append(cpu.r[4])
    for i in (0,delta):
        for addr,value in [(O+0x84,F+i),(O+0x74,TOP+i),(F+4,O+i),(F+8,ctx['kind']),(F+0x24,10),
                           (F+0x18,55+i),(W+0x84,P+i),(W+0x74,D+i),(P+8,O+i),(P+0x14,55+i),
                           (P+0x278,update),(P+0x268,100),(P+0x29C,1),(P+0x100,1)]:
            c.write(addr+i,value)
        c.write(F+i+0xd,int(bool(i)),1);c.write(P+i+0x11,int(bool(i)),1)
        c.float_at(TOP+i+0x1c,500 if i else -500)
        c.run(update,a0=W+i)
        assert c.r[2]==0 and c.float_at(D+i+0x1c)==(500 if i else -500)
    assert costs==[F,F+delta]
    c.run(L['MundoFire.toggle_'],a0=O+delta)
    assert c.read(P+0x268)==99 and c.read(P+0x100)==1
    assert not c.read(P+delta+0x268) and not c.read(P+delta+0x100)
    print('Fire WP constructor, 360 ticks, following, real per-target hurt/shield timers, self costs, off, interruptions and two-player owner isolation passed.')
