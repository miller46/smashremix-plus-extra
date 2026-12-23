"""Run the compiled grab through hold input, paired travel, release and return."""
from bind import *
import check,re
sys.path.insert(0,str(ROOT/'tests'))
import test_achilles_recovery as rec
from test_achilles_recovery import O,FP,V,VFP,TOP,VTOP,HAND,HEAVY,CHILD,THIRD
from test_achilles_signatures import symbols
from scripts.scorpion.probe_grab_anchor import AnchorRom
from scripts.scorpion.audit_specials import matrix
from scripts.achilles.native_audit import worlds
folder=OUT/sys.argv[1]
class Native(AnchorRom):
    @staticmethod
    def offset(address):
        if 0x80000400<=address<0x80050000:return address-0x7ffff400
        return AnchorRom.offset(address)
rom=Native(folder/'ssb64asm_extra.z64')
labels=symbols(folder/'symbols.log')
receipt=read(folder/'build.json')
assert inventory(DEST)==receipt['inputs'] and digest(folder/'ssb64asm_extra.z64')==receipt['sha256']
own=rom.fighter_id(labels['Character.ACHILLES_character_struct'])
assert int(receipt['id'],16)==own
files={k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',(folder/'File.asm').read_text())}
case=rec.AchillesRecoveryCompiledTests()
case.rom,case.labels,case.own_id,case.package,case.manifest=rom,labels,own,DEST,check.info
params=labels['Character.ACHILLES_param_array']
profile=read(DEST/'profile.json')
partner=read(folder/'partner.json')
assert partner['sha256']==receipt['sha256']
def child(c,phase,t):
    # A mirrored partner supplies sampled CapturePulled and Thrown2 transforms.
    # The separate scaled fixtures deliberately use nonzero offsets on all axes.
    if c.mirror:
        p=np.array(partner['frames'][phase][t])[1,:,3]
        for i in range(3):c.float_at(CHILD+0x1c+4*i,p[i])
    return v(*(c.float_at(CHILD+0x1c+4*i) for i in range(3)),1)
poses={}
for s,a in ROUTES.items():
    m=rom.word(0x80128dd8+a*20)>>22
    if s=='GRAB_WAIT':assert m==0x3fe
    else:
        assert [rom.word(params+12*m+i) for i in (0,4,8)]==[files['ACHILLES_ANIM_'+s],
            labels['AchillesRecoveryData.'+s.lower()],0x10000001]
    b=(DEST/'animations'/(s+'.bin')).read_bytes()
    poses[s]=[np.array(worlds(profile,b,t)) for t in range(META[s][0]+1)]
    for t,frame in enumerate(poses[s]):
        a=frame[25]
        xyz=attachment(s,t,frame[6])
        assert np.linalg.norm(xyz[3:6]-a[:3,3])<.25
        assert np.max(abs(a[:3,:3]-ry(xyz[1])@rx(xyz[0])))<.001
    if s in HITS:
        addr=labels['AchillesRecoveryData.'+s.lower()+'_descriptor']
        assert struct.unpack('>14i',rom.block(addr,56))==(*HITS[s],-1,0,361,0,0,20,0)
assert rom.word(labels['Character.on_action_changed.table']+own*4)==case.grablabel('on_action_changed_')
print('Five native routes including sentinel hold. Shield track and descriptors verified.',flush=True)
trs=(0x30,0x34,0x38,0x1c,0x20,0x24,0x40,0x44,0x48)
def top(c,node):
    return matrix([c.float_at(node+off) for off in trs])
def pose(c,s,t):
    c.current=s,t
    c.float_at(O+0x78,t)
def fixture(face=1,pct=0,scale=1.,other=1.,mirror=False):
    c=case.fixture()
    # Follow the real ground/air dispatch through the request for control.
    # The generic fixture otherwise substitutes its own end status here.
    c.traps.pop(0x800DEE54)
    c.exits=[]
    c.traps[0x8013E1C8]=lambda cpu:c.exits.append('idle')
    c.traps[0x8013F9E0]=lambda cpu:c.exits.append('fall')
    c.mirror=mirror
    if mirror:c.write(VFP+8,own)
    c.write(FP+0x928,HAND+0x100)
    c.write(FP+0x44,face&0xffffffff)
    c.write(FP+0x2c,pct)
    c.float_at(TOP+0x34,face*pi/2)
    c.float_at(FP+0xfc,1.)
    c.float_at(TOP+0x1c,700.)
    c.float_at(TOP+0x24,39.)
    c.float_at(VTOP+0x1c,700+face*465.*scale)
    c.float_at(VTOP+0x24,39.)
    for i in range(3):
        c.float_at(TOP+0x40+4*i,1.05*scale)
        c.float_at(VTOP+0x40+4*i,other)
        c.float_at(CHILD+0x1c+4*i,(12,329,-19)[i])
    c.cues=[]
    def gfx(x):
        c.cues.append((*c.current,'GFX',x.r[5],x.r[6]))
        x.r[2]=0
    def sfx(x):
        c.cues.append((*c.current,'SFX',x.r[4]))
        x.r[2]=0
    c.traps[0x800EABDC]=gfx
    c.traps[0x800269C0]=sfx
    c.map(0x80130240,rom.block(0x80130240,8))
    c.traps.pop(0x800EDA0C)
    def anchor(x):
        assert x.r[5]==HEAVY and c.read(FP+0x95c)==HEAVY
        c.matrix_nodes.append(x.r[5])
        s,t=c.current
        w=top(c,TOP)@poses[s][t][25]
        w[:3,:3]/=np.linalg.norm(w[:3,:3],axis=0)
        for row in range(4):
            for k in range(4):x.float_at(x.r[4]+(4*row+k)*4,w[k,row])
    c.traps[0x800C9A38]=anchor
    return c

def main(c):c.run(c.read(FP+0x9d4),a0=O)
def physics(c):c.run(c.read(VFP+0x9e0),a0=V)
def commands(c,s,t):
    pose(c,s,t)
    c.run(0x800e02a8,a0=O)
def catch(c,when=4):
    c.current=('GRAB',0)
    c.run(0x80149ba8,a0=O)
    assert c.read(FP+0x24)==0xa6 and not c.read(FP+0x294)
    for t in range(1,when+1):
        commands(c,'GRAB',t)
        assert bool(c.read(FP+0x294))==(4<=t<8)
        if c.read(FP+0x294):
            assert (c.read(FP+0x29c),c.read(FP+0x2a8),c.float_at(FP+0x2b8))==(10,HAND,155)
        if t==20:c.float_at(O+0x78,-1)
        main(c)
    if when==20:
        assert not c.damage and c.exits==['idle'] and not c.read(FP+0x840)
        return
    hook=c.read(FP+0x83c)
    assert hook==case.grablabel('capture_')
    c.write(FP+0x830,V)
    c.run(0x80149f04,a0=O)
    pose(c,'GRAB_PULL',0)
    child(c,'PULL',0)
    c.r[5]=O
    c.run(hook,a0=V)
    assert (c.read(FP+0x840),c.read(VFP+0x844),c.read(FP+0x24))==(V,O,0xa7)
    assert c.read(VFP+0x9e0)==case.grablabel('victim_physics_')
    pulled=[]
    for t in range(9):
        q=child(c,'PULL',t)
        if t:
            commands(c,'GRAB_PULL',t)
            physics(c)
        w=top(c,TOP)@poses['GRAB_PULL'][t][25]
        pos=(top(c,VTOP)@q)[:3]
        relative=np.linalg.inv(top(c,TOP))@top(c,VTOP)
        pulled.append(dict(center=(relative@q)[:3].round(4).tolist(),
                           basis=relative[:3,:3].round(6).tolist()))
        assert np.linalg.norm((w[:3,3]-pos)[[0,2]])<1,(t,pos,w[:3,3],top(c,VTOP))
        if t==8:c.float_at(O+0x78,-1)
        if t:main(c)
    assert c.read(FP+0x24)==0xa8
    physics(c)
    assert c.read(VFP+0x24)==0xac
    assert c.read(FP+0xb18)==60
    return pulled

def stick(c,x,prior=0,button=0):
    c.write(FP+0x1c2,x&255,1)
    c.write(FP+0x1c4,prior&255,1)
    c.write(FP+0x1be,button,2)
    assert c.read(FP+0x9d8)==0 and c.read(FP+0x9dc)==case.grablabel('wait_interrupt_')
    c.run(c.read(FP+0x9dc),a0=O)
    return c.read(FP+0x24)

def attempt(face,back,pct,scale=1.,other=1.,when=4,mirror=False):
    c=fixture(face,pct,scale,other,mirror)
    pulled=catch(c,when)
    for x,last in ((19,0),(-19,0),(62,60),(-49,-40),(0,0)):
        assert stick(c,x,last)==0xa8
        physics(c)
    s='THROW_B' if back else 'THROW_F'
    assert stick(c,(-20 if back else 20)*face)==ROUTES[s]
    assert c.read(FP+0x848)==labels['AchillesRecoveryData.'+s.lower()+'_descriptor']
    state=c.read(VFP+0x24)
    assert 0xb9<=state<=0xbb
    if mirror:assert state==0xba
    n,_,marks=META[s]
    release=marks['RELEASE']
    path=[]
    for t in range(n+1):
        if t:commands(c,s,t)
        else:pose(c,s,0)
        assert c.read(FP+0x184)==((2 if back else 1) if t==release else 0)
        if t<=release:
            q=child(c,'THROWN',t)
            physics(c)
            w=top(c,TOP)@poses[s][t][25]
            vt=top(c,VTOP)
            point=(vt@q)[:3]
            assert np.linalg.norm(point-w[:3,3])<.6,(s,t,point,w)
            # Save the actual orientation relative to Achilles' stage-facing frame.
            actual=(np.linalg.inv(top(c,TOP))@vt)[:3,:3]
            actual/=np.linalg.norm(actual,axis=0)
            assert np.max(abs(actual-poses[s][t][25][:3,:3]))<.002,(s,t,actual)
            if t==0:assert np.max(abs(actual-ry(pi)))<.002
            path.append(dict(center=(np.linalg.inv(top(c,TOP))@v(*point,1))[:3].round(4).tolist(),
                             basis=actual.round(6).tolist()))
        main(c)
        assert len(c.damage)==int(t>=release)
        if t>=release:
            assert (c.read(FP+0x840),c.read(VFP+0x844),c.read(FP+0x184))==(0,0,0)
        assert c.exits==([] if t<n else ['idle']),(s,t,c.exits)
    hit=HITS[s]
    power=hit[1]+(hit[1]*pct+399)//400
    assert c.percent==[(VFP,power)] and c.damage[0]['damage']==power,(c.damage,c.percent)
    assert c.damage[0]['angle']==hit[2] and c.damage[0]['lr']==((face if back else -face)&0xffffffff),c.damage
    assert set(c.matrix_nodes)=={HEAVY}
    if mirror:
        assert np.max(abs(np.array(pulled[-1]['basis'])-path[0]['basis']))<.002,(pulled[-1],path[0])
        assert np.linalg.norm(np.array(pulled[-1]['center'])-path[0]['center'])<10,(pulled[-1],path[0])
    assert (s,release,'GFX',31,10) in c.cues and (s,release,'SFX',0x2b) in c.cues
    print(s,face,pct,scale,other,hex(state),'damage',power,'exit',c.exits,flush=True)
    return dict(slot=s,mirror=mirror,face=face,pct=pct,scale=scale,opponent=other,when=when,control=c.exits,damage=power,
                state=state,release=release,path=path,pulled=pulled,cues=c.cues)
if __name__=='__main__':
    pair=[attempt(f,back,0,1.,1.05,4,True) for f in (1,-1) for back in (False,True)]
    catch(fixture(),20)
    print('Miss exits',flush=True)
    runs=[attempt(face,back,pct,scale,other,when) for pct,scale,other,when in
          [(0,1.,1.,4),(60,.75,1.32,5),(120,1.4,.7,6),(120,1.,1.,7)]
          for face in (1,-1) for back in (False,True)]
    for button in (False,True):
        c=fixture()
        catch(c)
        if not button:c.write(FP+0xb18,1)
        assert stick(c,0 if button else -70,button=0x4000 if button else 0)==0xa9
    case.test_real_native_takeover_and_ko_leave_no_damage_or_foreign_pair_writes()
    case.test_missing_release_event_and_terminal_clock_separate_real_pair_without_damage()
    print('Timeout, button, takeover, interruption and skipped release passed')
    check.write(folder/'grips.json',dict(sha256=receipt['sha256'],id=own,runs=runs,mirror=pair,live=False))
