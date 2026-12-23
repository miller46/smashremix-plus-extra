"""Run A05's compiled aerials and landing decisions with the local native CPU fixture."""
from aerials import *
from stage import OUT,DEST,PREVIOUS
from weapons import contacts,events
from scripts.build_bomberman_motion29 import digest,inventory
import check,sys,re
sys.path.insert(0,str(ROOT/'tests'))
from test_achilles_signatures import AchillesRom,AchillesCompiledTests,O,FP,TOP,OTHER,HAND,PARTS,symbols
from test_achilles_recovery import AchillesRecoveryCompiledTests
folder=OUT/sys.argv[1]
if 'full' in sys.argv:check.verify(folder)
receipt=check.read(folder/'build.json')
assert inventory(DEST)==receipt['inputs'] and digest(folder/'ssb64asm_extra.z64')==receipt['sha256']
rom=AchillesRom(folder/'ssb64asm_extra.z64')
labels=symbols(folder/'symbols.log')
files={k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',(folder/'File.asm').read_text())}
own=rom.fighter_id(labels['Character.ACHILLES_character_struct'])
assert own==int(receipt['id'],16)
kit=AchillesCompiledTests()
r=AchillesRecoveryCompiledTests()
for obj in (kit,r):
    obj.rom,obj.labels,obj.own_id,obj.package,obj.manifest=rom,labels,own,DEST,check.info
params=labels['Character.ACHILLES_param_array']
def row(a):return 0x80128dd8+a*20
def callbacks(a):return [rom.word(row(a)+4*i) for i in range(1,5)]
def data(a):return params+12*(rom.word(row(a))>>22)
def enter(s,face=1,pct=0):
    a=ROUTES[s]
    c=r.fixture()
    c.write(FP+0x14c,int(s in AIR))
    c.write(FP+0x148,2 if s in AIR else 0,1)
    c.write(FP+0x2c,pct)
    c.write(FP+0x44,face&0xffffffff)
    c.float_at(FP+0xfc,1.)
    c.write(FP+0x198,rom.word(data(a)+8))
    c.write(FP+0x8e8+10*4,HAND+0x100)
    c.cues=[]
    def sound(cpu):
        c.cues.append((int(c.float_at(O+0x78)),'SFX',cpu.r[4]))
        cpu.r[2]=0
    def effect(cpu):
        c.cues.append((int(c.float_at(O+0x78)),'GFX',cpu.r[5],cpu.r[6]))
        cpu.r[2]=0
    c.traps[0x800269C0]=sound
    c.traps[0x800EABDC]=effect
    c.r[4:7]=[O,a,0]
    c.traps[0x800E6F24](c)
    c.traps.pop(0x800EDF24)
    assert callbacks(a)==[c.read(FP+o) for o in (0x9d4,0x9d8,0x9e0,0x9e4)]
    return c
def step(c,t):
    c.float_at(O+0x78,t)
    c.write(FP+0x1c,t)
    c.run(0x800E02A8,a0=O)
def transform(c,addr,b,m,face):
    j=b[0]
    device=c.read(FP+0x8e8+j*4)
    assert (c.read(addr+4),c.read(addr+0x14),c.read(addr+0x10))==(0,device,0)
    w=np.eye(4)
    w[:3]=ry(face*pi/2)@m[j-4]*1.05
    w[:3,3]+=v(610,480,0)
    c.write(device+4,O)
    c.write(device+0x84,PARTS)
    c.write(PARTS+5,1,1)
    for r in range(4):
        for k in range(4):c.float_at(PARTS+0x50+4*(k*4+r),float(w[r,k]))
    for k in range(3):c.write(addr+0x44+4*k,c.read(addr+0x18+4*k))
    c.r[5]=addr+0x44
    c.run(0x800EDF24,a0=device)
    center=v(*(c.float_at(addr+0x44+4*k) for k in range(3)))
    expected=(w@v(*b[3:6],1))[:3]
    assert max(abs(center-expected))<.002,(b,center,expected)
    return center
def validate(s):
    n,_,marks=META[s]
    a=ROUTES[s]
    location=data(a)
    assert [rom.word(location+i) for i in (0,4,8)]==[files['ACHILLES_ANIM_'+s],labels['AchillesCombatData.'+s.lower()],1],s
    if s in AIR:assert callbacks(a)[3]==0x80150A08 and data(a+5)==location+60
    frames=list(check.decode(s))
    track={}
    positions=[]
    for face,pct in [(1,0),(-1,0),(1,60),(-1,60),(1,120),(-1,120)]:
        c=enter(s,face,pct)
        for t in range(n+1):
            if t:step(c,t)
            lag=s in AIR and marks['LAG_ON']<=t<marks['LAG_OFF']
            assert c.read(FP+0x180)==100*int(lag),(s,t)
            active=s in AIR and marks['HIT_ON']<=t<marks['HIT_OFF']
            second=s=='FAIR' and marks['POINT_ON']<=t<marks['POINT_OFF']
            boxes=contacts(s,second) if active or second else []
            if boxes:track[t]=boxes
            for j in range(4):
                addr=FP+0x294+0xc4*j
                assert bool(c.read(addr))==(j<len(boxes)),(s,t,j)
                if j>=len(boxes):continue
                b=boxes[j]
                assert c.read(addr+12)==b[9]+(b[9]*pct+399)//400
                assert abs(c.float_at(addr+36)-b[6])<.001
                assert c.read(addr+40)==b[16]
                point=transform(c,addr,b,frames[t],face)
                if face==1 and j==0 and not pct:positions.append([t,round(point[0]-610,1),round(point[1]-480,1)])
        ends=[]
        c.traps[0x8013E1C8]=lambda cpu:ends.append('wait')
        c.traps[0x8013F9E0]=lambda cpu:ends.append('fall')
        for t in (1,0):
            c.float_at(O+0x78,t)
            c.run(callbacks(a)[0],a0=O)
            assert ends==([] if t else ['fall' if s in AIR else 'wait']),(s,t,ends)
    expected=[]
    for t,cmds in sorted(events(s).items()):
        for e in cmds:
            if e.startswith('SFX'):expected.append((t,'SFX',int(e[4:-1],16)))
            if e.startswith('CREATE_GFX'):
                bone,id=map(int,e[11:-1].split(',')[:2])
                expected.append((t,'GFX',id,bone))
    assert c.cues==expected,(s,c.cues,expected)
    print(s,'passed',len(positions),'active ticks',flush=True)
    return dict(n=n,id=a,marks=marks,contacts=track,centers=positions,cues=c.cues)
moves={s:validate(s) for s in META}

def victims(s):
    c=enter(s)
    c.map(0x801311a0,bytes(16)) # native hit-record work area
    marks=META[s][2]
    for t in range(1,marks.get('POINT_OFF',marks['HIT_OFF'])):
        step(c,t)
        if t==marks['HIT_ON']:
            c.r[4:8]=[FP,0,OTHER,0]
            c.write(c.r[29]+0x10,0)
            c.write(c.r[29]+0x14,0)
            c.run(0x800E26BC)
        for i in range(4):
            p=FP+0x294+0xc4*i
            if not c.read(p):continue
            if t<marks['HIT_OFF']:
                assert c.read(p+0x5c)==OTHER and c.read(p+0x60)&0x80000000
            else:assert not c.read(p+0x5c)
for s in AIR:victims(s)
print('One victim list per active sweep, reset for the second fair strike',flush=True)

def collision(s,t,landed,speed,z):
    a=ROUTES[s]
    m=META[s][2]
    c=enter(s)
    for tick in range(1,t+1):step(c,tick)
    c.write(FP+0x9c4,0x81010000)
    c.write(0x81010064,params)
    c.write(FP+0x28,rom.word(row(a))>>22)
    c.write(FP+0x160,z)
    c.write(FP+0x149,0xa5,1)
    c.write(FP+0x14a,0x5a,1)
    c.write(FP+0x14b,0xd3,1)
    c.float_at(FP+0x4c,speed)
    c.traps[0x800DE6B0]=lambda cpu:cpu.r.__setitem__(2,int(landed))
    for name in ('entry_improved_ai','entry_z_cancel_opts','entry_punish_on_failed_z_cancel','entry_flash_on_z_cancel'):
        p=labels['Toggles.'+name]
        c.map(p,rom.block(p,8))
        c.write(p+4,0)
    for name in ('VsStats.z_cancel_miss_tracker','VsStats.z_cancel_success_tracker'):
        p=labels[name]
        c.map(p,rom.block(p,16))
    # Keep the real preserve-HIT decision, skipping unrelated resource loading.
    changes=[]
    def status(cpu):
        regs,fl,state=cpu.r.copy(),cpu.f.copy(),(cpu.hi,cpu.lo,cpu.condition,cpu.pc)
        flags=cpu.read(cpu.r[29]+0x10)
        changes.append((cpu.r[5],cpu.r[6],cpu.r[7],flags))
        cpu.write(FP+0x24,cpu.r[5])
        stack=cpu.r[29]-0x200
        cpu.r[29]=stack
        cpu.r[17]=FP
        cpu.write(stack+0x90,O)
        cpu.write(stack+0xa0,flags)
        cpu.run(0x800e6fb0,stop_at=0x800e6fdc)
        cpu.r[:],cpu.f[:]=regs,fl
        cpu.hi,cpu.lo,cpu.condition,cpu.pc=state
    c.traps[0x800e6f24]=status
    def slots():return [c.read(FP+0x294+i*0xc4) for i in range(4)]
    before=slots()
    assert 0x800e8518 not in c.traps
    c.run(callbacks(a)[3],a0=O)
    if landed:
        assert len(changes)==1,(s,t,changes)
        if m['LAG_ON']<=t<m['LAG_OFF'] and z>=11:
            assert changes==[(a+5,0,0x3f800000,0)],(s,t,changes)
        elif speed>-20:assert changes[0][0]==10
        else:assert changes[0][0] in (31,32)
        assert not any(slots()) and not c.read(FP+0x14c) and not c.read(FP+0x148,1)
    else:
        assert not changes and slots()==before and c.read(FP+0x14c)==1 and c.read(FP+0x148,1)==2
    assert c.read(FP+0x149,1)==0xa5 and c.read(FP+0x14a,1)==0x5a and c.read(FP+0x14b,1)==0xd3
    return changes[0][0] if changes else a
for s in AIR:
    n,_,marks=META[s]
    tests=[(t,land,-30,255) for t in range(n) for land in (False,True)]
    for t in (marks['HIT_ON'],marks['LAG_OFF']-1,marks['LAG_OFF']):
        tests.extend((t,True,v,z) for v in (-19,-20,-30) for z in (10,11))
    moves[s]['cases']=[[*test,collision(s,*test)] for test in tests]
    print(s,len(tests),'landing and cancel cases passed',flush=True)
c=kit.fixture()
c.write(FP+0x14c,1)
c.write(FP+0x148,2,1)
c.float_at(FP+0x4c,-12.)
c.write(FP+0x294,1)
c.run(0x801508e0,a0=O)
assert (c.read(FP+0x148,1),c.float_at(FP+0x4c),c.read(FP+0x294))==(2,-12.,1)
check.write(folder/'air.json',dict(rom=receipt['sha256'],id=own,moves=moves,live=False))
