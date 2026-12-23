"""Exercise M07 air controls and event clocks against the actual compiled ROM.
The resource loader, item/catch services, RNG, audio output, graphics and world
contacts are outside these tests. The status, command and landing code is native.
"""
from ward import *
from tests.test_drmundo_combat_runtime import MundoCombatCompiledTests,O,FP,TOP
from tests.test_drmundo_air_runtime import FullAirRom
from tests.test_drmundo_dash_runtime import MundoDashCompiledTests,DashRom
from tests.blitz_mips import symbols
import struct

d=dest()
rom=d/'ssb64asm_extra.z64'
g=read(d/'air.json')
assert digest(rom)==g['sha256']==read(d/'build.json')['sha256']
assert files(PKG)==read(d/'build.json')['inputs']
L=symbols(d/'symbols.log')
image=FullAirRom(rom)
info=read(PKG/'source-manifest.json')
own=int(read(d/'build.json')['id'],16)
def setup(f,img):
    f.rom=img;f.package=PKG;f.own_id=own;f.labels=L;f.manifest=info
    return f

f=setup(MundoCombatCompiledTests(),image)
out=dict(sha256=digest(rom))
def control(side=1):
    c=f.fixture()
    f.charge_services(c)
    c.write(FP+0x44,side&0xffffffff)
    c.write(TOP+4,O);c.write(TOP+0x14,1)
    c.write(FP+0x2c,41)
    c.map(0x801311a0,bytes(32))
    address=L['Accessibility.ParamMakeEffect.gobj']
    c.map(address,bytes(4))
    c.aud=[];c.fx=[]
    def audio(cpu):
        c.aud.append([int(c.float_at(O+0x78)),'sound',cpu.r[4]])
        cpu.r[2]=0
    def visual(cpu):
        c.fx.append([int(c.float_at(O+0x78)),'effect',cpu.r[5],cpu.r[6]])
        cpu.r[2]=0
    c.traps[0x800269c0]=audio;c.traps[0x800eabdc]=visual
    for service in (0x80018994,0x80018a30,0x80149e24,0x80146064):
        c.traps[service]=lambda cpu:cpu.r.__setitem__(2,0)
    return c

def step(c,t):
    c.float_at(O+0x78,t)
    c.write(FP+0x1c,t)
    c.run(0x800e02a8,a0=O)

def events():
    samples=[];interrupts=0
    for slot,row in g['actions'].items():
        action=row['action']
        m=row['marks']
        for side in (-1,1):
            c=control(side)
            c.write(FP+0x14c,int(slot in AERIALS))
            f.begin(c,action)
            for t in range(m['END']+1):
                if t:step(c,t)
                hits=[b for b in row['hits'] if b['t']<=t<next(i for i in row['clears'] if i>b['t'])]
                for i in range(4):
                    addr=FP+0x294+0xc4*i
                    assert bool(c.read(addr))==(i<len(hits)),(slot,t,i)
                    if i>=len(hits):continue
                    h=hits[i]
                    assert (c.read(addr+4),c.read(addr+8),c.read(addr+12),c.float_at(addr+36),c.read(addr+40))==(
                        0,h['joint'],h['damage'],h['radius'],h['angle']),(slot,t,i)
                assert c.read(FP+0x180)==(100 if slot in AERIALS and m['AUTO_CANCEL_OFF']<=t<m['AUTO_CANCEL_ON'] else 0)
            assert c.read(FP+0x2c)==41 and not c.heals
            assert c.fx==[cue for cue in row['cues'] if cue[1]=='effect'],(slot,c.fx)
            expected=[cue for cue in row['cues'] if cue[1]=='sound']
            actual=[cue for cue in c.aud if cue[2] in g['sounds'].values()]
            assert actual==expected,(slot,c.aud,expected)
            samples.append([slot,side,m['END']+1,c.aud,c.fx])
            for start in sorted({hit['t'] for hit in row['hits']}):
                c=control(side);f.begin(c,action)
                for t in range(1,start+1):step(c,t)
                assert c.read(FP+0x294)
                c.write(FP+0x24,0x34);c.run(0x800e8518,a0=O)
                assert not any(c.read(FP+0x294+0xc4*i) for i in range(4))
                interrupts+=1
    out.update(playbacks=samples,interrupts=interrupts)
    print('All event windows, effects, sounds, no healing and',interrupts,'interruptions passed')

def enter(side,jumps):
    c=control(side)
    c.write(FP+0x9c4,L['Character.DRMUNDO_character_struct'])
    c.traps[0x800e0830]=lambda cpu:None
    c.write(FP+0x14c,int(jumps!=0))
    c.write(FP+0x148,jumps,1)
    return c

def selectors():
    cases=[]
    for side in (-1,1):
        for x,y,s in [(0,0,None),(19,19,'NAIR'),(-19,-19,'NAIR'),(20,0,'FAIR'),
                (-20,0,'BAIR'),(0,20,'UAIR'),(0,-20,'DAIR'),(60,71,'FAIR'),
                (60,72,'UAIR'),(-60,71,'BAIR'),(-60,72,'UAIR'),(-60,-71,'BAIR'),
                (-60,-72,'DAIR'),(60,-71,'FAIR'),(60,-72,'DAIR')]:
            c=enter(side,1)
            c.traps[0x800f3794]=lambda cpu:cpu.r.__setitem__(2,0)
            c.write(FP+0x1b4,0x8000,2)
            c.write(FP+0x1be,0x8000 if s else 0,2)
            c.write(FP+0x1c2,x*side,1);c.write(FP+0x1c3,y,1)
            c.run(0x80150b00,a0=O,limit=240000)
            assert c.statuses==([SLOTS[s]] if s else []),(x,y,s,side,c.statuses)
            cases.append([side,x*side,y,s])
    out['inputs']=cases
    print(len(cases),'stick selections passed')

def finish():
    f.test_actual_common_animation_ends_and_no_donor_down_air_bounce()
    finishes=[]
    for slot,r in g['actions'].items():
        for side in (-1,1):
            for jumps in ((1,2) if slot in AERIALS else (0,)):
                c=enter(side,jumps)
                c.traps.pop(0x800dee54,None)
                f.begin(c,r['action'])
                end=r['marks']['END']
                for t in range(1,end+1):
                    step(c,t)
                    if t<end-1:continue
                    c.float_at(O+0x78,1. if t<end else 0.)
                    c.run(r['callbacks'][0],a0=O,limit=100000)
                    expected={0:10,1:26,2:27}[jumps]
                    assert c.statuses==([expected] if t==end else []),(slot,t,jumps,c.statuses)
                assert not any(c.read(FP+0x294+i*0xc4) for i in range(4))
                finishes.append([slot,side,end,jumps,expected])
    out['exits']=finishes
    print(len(finishes),'natural exits passed')

def collide(slot,side,t,landed,speed,z,fast):
    c=enter(side,2)
    a=SLOTS[slot]
    c.write(FP+0x28,image.word(f.record(a))>>22)
    c.write(FP+0x160,z)
    c.write(FP+0x149,0xa5,1);c.write(FP+0x14a,0x5ad3,2)
    f.begin(c,a)
    for k in range(1,t+1):step(c,k)
    c.write(FP+0x18c,c.read(FP+0x18c)|(0x80000 if fast else 0))
    c.float_at(FP+0x4c,speed)
    c.traps[0x800de6b0]=lambda cpu:cpu.r.__setitem__(2,int(landed))
    for name in ('entry_improved_ai','entry_z_cancel_opts','entry_punish_on_failed_z_cancel','entry_flash_on_z_cancel'):
        addr=L['Toggles.'+name]
        c.map(addr,image.block(addr,8));c.write(addr+4,0)
    for name in ('VsStats.z_cancel_miss_tracker','VsStats.z_cancel_success_tracker'):
        addr=L[name];c.map(addr,image.block(addr,16))
    f.landing_status_boundary(c)
    def boxes():return [c.read(FP+0x294+i*0xc4) for i in range(4)]
    before=boxes()
    c.run(g['actions'][slot]['callbacks'][3],a0=O)
    if landed:
        lag=COMBAT[slot]['lag_on']<=t<COMBAT[slot]['lag_off'] and z>=11
        expected=a+5 if lag else 10 if speed>-20 else 32 if fast and speed<=-100 else 31
        assert c.statuses==[expected],(slot,t,speed,z,fast,c.statuses,expected)
        assert not any(boxes()) and not c.read(FP+0x14c) and not c.read(FP+0x148,1)
    else:
        assert not c.statuses and boxes()==before and c.read(FP+0x14c)==1 and c.read(FP+0x148,1)==2
    assert c.read(FP+0x149,1)==0xa5 and c.read(FP+0x14a,2)==0x5ad3
    return c.statuses[-1] if landed else a

def landings():
    cases={}
    for slot in AERIALS:
        m=markers(slot)
        tests=[]
        for side in (-1,1):
            for t in [m['HIT_ON'],m['AUTO_CANCEL_OFF']-1,m['AUTO_CANCEL_OFF'],m['AUTO_CANCEL_ON']-1,m['AUTO_CANCEL_ON']]:
                for speed,z,fast in [(-30,255,False),(-19,10,False),(-20,10,False),(-30,11,False),
                        (-110,10,True),(-110,11,True),(-110,10,False)]:
                    tests.append((side,t,True,speed,z,fast))
        for t in range(m['END']):
            tests.append((1,t,True,-30,255,False))
            tests.append((-1,t,False,-30,255,False))
        cases[slot]=[[*case,collide(slot,*case)] for case in dict.fromkeys(tests)]
        print(slot,len(cases[slot]),'landing, airborne and cancel cases passed')
    out['landings']=cases

if __name__=='__main__':
    for test in (selectors,events,finish,landings):
        if len(sys.argv)<3 or test.__name__ in sys.argv[2:]:test()
    save(d/('native.json' if len(sys.argv)<3 else 'partial.json'),out)
