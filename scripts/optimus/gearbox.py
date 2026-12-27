"""Exercise compiled moves with engine transitions and kinetics captured as boundaries."""
from tests.blitz_mips import Mips

def test(rom,labels):
    q=Mips(rom)
    q.map(0x81000000,bytes(0x10000))
    left,right=0x81000000,0x81004000
    def call(name,o):q.run(labels['Prime.'+name+'_'],a0=o)
    def status(o):return q.read(o+0x1024)
    def change(cpu):
        obj,state=cpu.r[4:6]
        assert obj in (left,right)
        cpu.write(obj+0x1024,state)
        cpu.float_at(obj+0x78,0)
    q.traps[0x800e6f24]=change
    q.traps[0x800deec8]=lambda c:c.write(c.r[4]+0x14c,1)
    q.traps[0x800dee98]=lambda c:c.write(c.r[4]+0x14c,0)
    q.traps[0x800dee54]=lambda c:c.write(c.r[4]+0x1024,10 if not c.read(c.r[4]+0x114c) else 26)
    q.traps[0x801438f0]=lambda c:c.write(c.r[4]+0x1024,58)
    for pc in (0x800d87d0,0x800d8d68,0x800d8bb4,0x800d90e0):q.traps[pc]=lambda c:None
    results=[]
    for o,lr in ((left,1),(right,-1)):
        p=o+0x1000
        for a,v in [(o+0x84,p),(p+4,o),(p+0x44,lr),(p+0x9c8,p+0x1800),(p+0x1864,2),(p+0x14c,int(lr<0))]:
            q.write(a,v)
        for off,v in [(0x1b4,0x8000),(0x1b6,0x4000),(0x1b8,0x2000),(0x1bc,0x4000)]:
            q.write(p+off,v,2)
        call('down',o)
        assert status(o)==0xe6
        for tick in range(37):
            q.float_at(o+0x78,tick)
            call('main',o)
            call('physics',o)
            assert q.float_at(p+0x48)==lr*(72 if 12<=tick<23 else 36 if 23<=tick<27 else 0)
            if tick==17:call('land' if lr<0 else 'depart',o)
            assert status(o)==(0xe6 if tick<36 else 0xe7)
        for i in range(1200):
            q.float_at(o+0x78,i%32)
            call('main',o)
            assert status(o)==0xe7
        for stick in (0,65,0,-65,0):
            q.write(p+0x1c2,stick,1)
            call('physics',o)
            assert q.float_at(p+0x48)==(52 if stick>0 else -52 if stick<0 else 0)
        results.append(dict(facing=lr,drive_ticks=1200,steer=True))
    for button in (0x8000,0x4000):
        q.write(left+0x11be,button,2)
        call('main',left)
        q.write(left+0x11be,0,2)
        ram=button==0x8000
        assert status(left)==(0xe8 if ram else 0xe9)
        for tick in range(1,29 if ram else 19):
            q.float_at(left+0x78,tick)
            call('main',left)
            call('physics',left)
            assert status(right)==0xe7
        assert status(left)==(0xe7 if ram else 26)
    q.write(right+0x11be,0x4000,2)
    q.write(right+0x11c3,64,1)
    call('main',right)
    assert status(right)==0xeb
    for i in range(1,35):
        q.float_at(right+0x78,i)
        call('main',right)
        if i==7:
            assert q.float_at(right+0x104c)==114 and q.float_at(right+0x1048)==-39
            assert q.read(right+0x1148,1)==2
    assert status(right)==58
    for o in (left,right):
        call('neutral',o)
        assert status(o)==0xe4
        for t in (0,1,17,40):
            q.float_at(o+0x78,t)
            call('main',o)
        assert status(o)==26
    return dict(players=results,ram=True,unfold=True,boost=True,axe=True,
        limits='Compiled callbacks, engine transition and velocity services trapped. No rendering or live controls.')
