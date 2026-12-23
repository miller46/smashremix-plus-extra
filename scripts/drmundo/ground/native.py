"""Exercise M06 ground controls and event clocks against the actual compiled ROM.
The resource loader, item/catch services, RNG, audio output, graphics and world
contacts are outside these tests. The status, command and charge code is native.
"""
from casebook import *
from tests.test_drmundo_combat_runtime import MundoCombatCompiledTests,O,FP,TOP
from tests.test_drmundo_air_runtime import FullAirRom
from tests.test_drmundo_dash_runtime import MundoDashCompiledTests,DashRom
from tests.blitz_mips import symbols
import struct

d=dest()
rom=d/'ssb64asm_extra.z64'
g=read(d/'ground.json')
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
                if slot.startswith('JAB'):assert c.read(FP+0x180)==int(slot=='JAB_1' and t>=14)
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

def chain():
    for key,code in [('jab_3',0x8014f0b4),('rapid_jab',0x8014f65c)]:
        assert image.word(L['Character.'+key+'.table']+own*4)==code
    for buffered in (False,True):
        c=control();f.begin(c,190);c.write(FP+0xb18,int(buffered))
        for t in range(1,15):
            step(c,t);c.run(0x8014e7b0,a0=O,stop_at=0x8014ead8)
            assert (c.pc==0x8014ead8)==(t==14 and buffered)
    out['buffered_jab_tick']=14
    print('Single and buffered jab windows passed')

def charge():
    holds=[]
    for s,row in g['actions'].items():
        if 'SMASH' not in s:continue
        for ticks in (12,60):
            c=control()
            ptr=f.charge_services(c,1)
            c.write(FP+0x24,row['action']);c.write(FP+0x1bc,0x8000,2)
            c.float_at(TOP+0x78,1.)
            for t in range(ticks+(ticks<60)):
                if t==ticks:c.write(FP+0x1bc,0,2)
                c.write(FP+0x1c,row['marks']['CHARGE_READY']-1+t)
                c.run(L['ChargeSmashAttacks.smash_attack_logic'],a0=O)
                assert c.float_at(TOP+0x78)==float(t==59 or t==ticks),(s,t)
            assert c.read(ptr)==ticks and c.read(ptr+4)==0
            f.begin(c,row['action'])
            for t in range(1,row['marks']['HIT_ON']+1):step(c,t)
            damage=c.read(FP+0x2a0)
            if ticks==60:assert damage==round(row['hits'][0]['damage']*1.4),(s,damage)
            holds.append([s,ticks,damage])
    out['charge']=holds
    print('All optional charge holds, release clocks and damage passed')

def selectors():
    cases=[]
    for facing in (-1,1):
        for first,entry in [(193,0x8014f760),(202,0x8014ffe0)]:
            for i,y in enumerate((60,25,0,-25,-60)):
                c=control(facing)
                c.write(FP+0x9c4,L['Character.DRMUNDO_character_struct'])
                c.write(FP+0x1c2,80*facing,1);c.write(FP+0x1c3,y,1)
                c.traps[0x800e0830]=lambda cpu:None
                c.run(entry,a0=O,limit=240000)
                assert c.statuses==[first+i],(facing,y,c.statuses,first+i)
                cases.append([facing,y,first+i])
    out['angles']=cases
    print('Both directions, all 20 native angle selections passed')

def carrier():
    r=setup(MundoDashCompiledTests(),DashRom(rom))
    r.profile=read(PKG/'profile.json')
    r.main=(PKG/'main.bin').read_bytes()
    r.attrs=r.profile['engine']['attribute_offset']
    r.size=struct.unpack_from('>f',r.main,r.attrs)[0]
    r.reference=info['dash_authoring']['native_reference']
    r.native=(PKG/'animations/DASH_ATTACK.bin').read_bytes()
    r.body=bytes.fromhex(info['dash_body_animation_hex'])
    r.tracks,r.root=split_body(r.native,r.body,r.reference)
    r.root_values=r.reference['root_values']['tz']
    r.native_root_trace=[]
    r.test_actual_hidden_selector_reuse_detach_eject_and_lock_clear()
    r.test_actual_cubic_carrier_and_native_physics_once_both_facings_sizes()
    out['dash_native_frames']=len(r.native_root_trace)
    print('Native dash carrier and displacement passed')
if __name__=='__main__':
    for test in [events,chain,charge,selectors,carrier]:
        if len(sys.argv)<3 or test.__name__ in sys.argv[2:]:test()
    save(d/('native.json' if len(sys.argv)<3 else 'partial.json'),out)
