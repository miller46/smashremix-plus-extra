"""M08 compiled search, hold, throws and ownership checks.
The engine parses the commands, selects and releases the victim. The test
supplies contact, loading, world transforms, AV and damage status services.
"""
from clinic import *
from tests.test_drmundo_grabs_runtime import (MundoGrabRuntimeTests,AnchorRom,
    N64,SSBtbl,O,FP,TOP,V,VFP,VTOP,CHILD,HEAVY,RIGHT,matrix,transform)
from tests.blitz_mips import symbols
from scripts.drmundo.native_recovery import worlds
from scripts.drmundo.grapple.hold import PARTS,rotations
import numpy as np,struct

d=dest()
rom=d/'ssb64asm_extra.z64'
L=symbols(d/'symbols.log')
info=read(PKG/'source-manifest.json')
g=read(d/'build.json')
assert digest(rom)==g['sha256'] and files(PKG)==g['inputs']
own=int(g['id'],16)

class Case(MundoGrabRuntimeTests):
    def fixture(self,**kwargs):
        c=super().fixture(**kwargs)
        # Resident arcsine coefficients used for the over-shoulder roll.
        c.map(0x8003e300,self.rom.data[0x3ef00:0x3f100])
        c.map(0x801311a0,bytes(32))
        c.map(L['Accessibility.ParamMakeEffect.gobj'],bytes(4))
        c.audio=[];c.fx=[]
        def audio(cpu):
            c.audio.append([*c.current_pose,cpu.r[4]])
            cpu.r[2]=0
        def fx(cpu):
            c.fx.append([*c.current_pose,cpu.r[5],cpu.r[6]])
            cpu.r[2]=0
        c.traps[0x800269c0]=audio
        c.traps[0x800eabdc]=fx
        return c
    def actor_world(self,c,joint):
        s,t=c.current_pose
        if (s,t) not in self.pose_cache:
            self.pose_cache[s,t]=np.array(worlds(self.profile,self.tracks[s],t))
        return top(c,TOP)@self.pose_cache[s,t][joint]

def top(c,node):
    return matrix(tuple(c.float_at(node+off) for off in (0x30,0x34,0x38,0x1c,0x20,0x24,0x40,0x44,0x48)))

h=Case()
h.rom=AnchorRom(rom);h.package=PKG;h.own_id=own;h.labels=L;h.manifest=info
h.profile=read(PKG/'profile.json')
h.struct=h.label('DRMUNDO_character_struct','Character')
h.table=SSBtbl.fromROM(N64(h.rom.data))
h.main=bytes(h.table[h.rom.word(h.struct)].extract('data'))
h.attrs=h.rom.word(h.struct+0x60)
h.size=struct.unpack_from('>f',h.main,h.attrs)[0]
h.geometry=info['grab_geometry'];h.pose_cache={}
h.tracks={s:(PKG/'animations'/(s+'.bin')).read_bytes() for s in GRABS}
h.body=bytes(h.table[h.rom.word(h.struct+0xc)].extract('data'))
assert abs(h.size-1.05)<1e-5
mirror=read(d/'partner.json')
assert mirror['sha256']==g['sha256']
rows=rotations(info['grapple']['hold'],h.tracks['GRAB_PULL'])

def attach(c,k,t):
    v=np.array(mirror['frames'][k][t])[1,:,3]
    for j,l in enumerate(v):c.float_at(CHILD+0x1c+j*4,l)
    return np.r_[v,1]

def location(c,q,thrown=False):
    m=top(c,VTOP)
    l=top(c,TOP)
    hand=h.actor_world(c,6)@np.array([*PALM_LOCAL_NATIVE,1])
    pos=m@q
    delta=hand-pos
    if not thrown:delta[1]=0
    assert np.linalg.norm(delta)<.55,(c.current_pose,hand,pos)
    turn=l[:3,:3]/np.linalg.norm(l[:3,:3],axis=0)
    basis=turn.T@m[:3,:3]/np.linalg.norm(m[:3,:3],axis=0)
    if thrown:
        ref=h.actor_world(c,25)[:3,:3]
        assert np.abs(turn@basis-ref/np.linalg.norm(ref,axis=0)).max()<.003,(c.current_pose,basis,ref)
    return dict(center=(turn.T@(pos[:3]-l[:3,3])).round(4).tolist(),
        basis=basis.round(6).tolist(),error=float(np.linalg.norm(delta)))

def run(c,off,actor=O):
    c.run(c.read((FP if actor==O else VFP)+off),a0=actor)

def enter(side,when,size=1.,partner=1.05):
    c=h.fixture(facing=side,size=size)
    c.write(VFP+8,own)
    for j in range(3):c.float_at(VTOP+0x40+4*j,partner)
    c.run(0x80149ba8,a0=O)
    for t in range(1,when+1):
        h.set_pose(c,'GRAB',t)
        c.run(0x800e02a8,a0=O)
        assert bool(c.read(FP+0x294))==(10<=t<14)
        if t==26:c.float_at(O+0x78,-1)
        run(c,0x9d4)
    if when==26:
        assert c.read(FP+0x24)==10 and not c.read(FP+0x840) and not c.damage
        return
    assert c.read(FP+0x83c)==h.label('capture_')
    c.write(FP+0x830,V);c.run(0x80149f04,a0=O)
    pulled=[]
    for t in range(19):
        h.set_pose(c,'GRAB_PULL',t)
        q=attach(c,'PULL',t)
        if not t:
            c.r[5]=O;c.run(h.label('capture_'),a0=V)
        else:
            c.run(0x800e02a8,a0=O)
            run(c,0x9e0,V)
        pulled.append(location(c,q))
        if t==18:c.float_at(O+0x78,-1)
        if t:run(c,0x9d4)
    run(c,0x9e0,V)
    assert (c.read(FP+0x24),c.read(VFP+0x24),c.read(FP+0xb18))==(168,172,60)
    assert c.read(FP+0x9d4)==h.label('inspect_') and c.read(FP+0x9dc)==h.label('wait_interrupt_')
    assert not c.read(FP+0x9d8) and not c.damage
    nodes=[]
    for j in PARTS:
        node=RIGHT if j==12 else 0x81013600+0x100*(j-8)
        nodes.append(node)
        c.write(FP+0x8e8+4*(j+4),node);c.write(node+4,O)
    return c,pulled,nodes

def inspect(c,nodes,t):
    assert c.read(FP+0xb18)==60-t
    w=len(c.writes)
    run(c,0x9d4)
    assert c.writes[w:]==[(p+off,4) for p in nodes for off in (48,52,56)],c.writes[w:]
    assert [c.read(p+off) for p in nodes for off in (48,52,56)]==rows[t]
    assert not c.read(FP+0x9d8)
    assert c.read(FP+0x840)==V and c.read(VFP+0x844)==O and not c.damage

def attempt(face,s,delay,when,size=1.,other=1.05):
    c,pull,nodes=enter(face,when,size,other)
    q=attach(c,'PULL',18)
    waiting=[]
    for t in range(delay):
        inspect(c,nodes,t)
        run(c,0x9dc)
        if c.read(FP+0x24)!=168:break
        run(c,0x9e0,V)
        waiting.append(location(c,q))
    if delay<60:
        c.write(FP+0x1c2,face*(80 if s=='THROW_F' else -80),1)
        c.write(FP+0x1c4,0,1)
        run(c,0x9dc)
    assert c.read(FP+0x24)==SLOTS[s] and c.read(VFP+0x24)==186,(s,delay,c.statuses)
    assert not c.read(FP+0x9d8) and not c.read(FP+0x9dc)
    assert c.read(FP+0x9d4)==h.label('throw_main_')
    path=[];signals=[]
    m=GRABS[s]
    for t in range(m['duration']+1):
        h.set_pose(c,s,t)
        if t:c.run(0x800e02a8,a0=O)
        flag=c.read(FP+0x184)
        if flag:signals.append((t,flag))
        if t<=m['release']:
            q=attach(c,'THROWN',t)
            run(c,0x9e0,V)
            path.append(location(c,q,True))
            assert not c.damage
        run(c,0x9d4)
        if t>=m['release']:
            assert len(c.damage)==1 and c.percent==[(VFP,m['damage'])]
            assert c.read(FP+0x840)==c.read(VFP+0x844)==c.read(FP+0x184)==0
        if c.read(FP+0x24)!=SLOTS[s]:break
    assert signals==[(m['release'],2 if s=='THROW_B' else 1)]
    assert c.damage[0]['lr']==(face if s=='THROW_B' else -face)&0xffffffff
    assert c.read(FP+0x24) in (10,14) and t==m['duration'],(s,t,c.statuses)
    assert sum(a==O and b in (169,170) for a,b in c.statuses)==1
    assert len(c.fx)==1 and c.fx[0][1]==(19 if s=='THROW_F' else 15),c.fx
    cues=c.audio.copy()
    c.write(FP+0x1c2,0,1)
    h.begin_search(c)
    assert c.read(FP+0x24)==166 and c.read(FP+0x294) and len(c.damage)==1
    result=dict(facing=face,slot=s,held=delay,catch=when,size=size,other=other,
        release=signals[0][0],damage=c.damage[0]['damage'],next_search=10,sounds=cues,effects=c.fx,
        errors=max(p['error'] for p in pull+waiting+path))
    return result,dict(GRAB_PULL=pull,GRAB_HOLD=waiting,**{s:path})
