"""Check A04 controls, tables, per-tick events and native carrier with the compiled CPU fixture."""
from normals import *
from stage import DEST,PARENT,OUT,A03,distance,dash_root
from install import events,contact
import check,sys,struct,re,math
sys.path.insert(0,str(ROOT/'tests'))
from test_achilles_signatures import AchillesRom,AchillesCompiledTests,O,FP,TOP,HAND,symbols
from test_achilles_recovery import AchillesRecoveryCompiledTests
from scripts.build_bomberman_motion29 import inventory,digest
from scripts.scorpion.dash_native_fixture import root_fixture,hidden_transition,detach_transn,TRANS,PARTS,AOBJS,SCRIPT
from scripts.scorpion.dash_layout import FLAGS
from tests.css_native_files import compiled_file_table

folder=OUT/sys.argv[1]
if 'full' in sys.argv:check.verify(folder)
receipt=check.read(folder/'build.json')
assert inventory(DEST)==receipt['inputs'] and digest(folder/'ssb64asm_extra.z64')==receipt['sha256']
# The C0 carrier also calls the resident cubic animation player.
from test_scorpion_special_runtime import ScorpionRom
rom=ScorpionRom(folder/'ssb64asm_extra.z64')
labels=symbols(folder/'symbols.log')
files={k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',(folder/'File.asm').read_text())}
base=labels['Character.ACHILLES_character_struct']
own=rom.fighter_id(base)
assert own==int(receipt['id'],16)
kit=AchillesCompiledTests()
r=AchillesRecoveryCompiledTests()
for obj in (kit,r):
    obj.rom,obj.labels,obj.own_id,obj.package,obj.manifest=rom,labels,own,DEST,check.info
kit.reflector=labels['AchillesMovesData.shield_reflector']
params=labels['Character.ACHILLES_param_array']
def row(a):return 0x80128dd8+a*20
def callbacks(a):return [rom.word(row(a)+4*i) for i in range(1,5)]
def data(a):return params+12*(rom.word(row(a))>>22)
def enter(s):
    a=ROUTES[s]
    c=r.fixture()
    c.float_at(FP+0xfc,1.)
    c.write(FP+0x198,rom.word(data(a)+8))
    c.write(FP+0x8e8+23*4,HAND+0x100)
    c.write(FP+0x8e8+21*4,HAND+0x200)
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
    assert callbacks(a)==[c.read(FP+o) for o in (0x9d4,0x9d8,0x9e0,0x9e4)]
    return c
def step(c,t):
    c.float_at(O+0x78,t)
    c.write(FP+0x1c,t)
    c.run(0x800E02A8,a0=O)

def verify(s):
    a=ROUTES[s]
    n,_,marks=META[s]
    location=data(a)
    scope='AchillesCombatData' if 'SMASH' in s else 'AchillesAttacksData'
    flags=FLAGS if s=='DASH_ATTACK' else 1
    assert [rom.word(location+i) for i in (0,4,8)]==[files['ACHILLES_ANIM_'+s],labels[scope+'.'+s.lower()],flags],s
    c=enter(s)
    timeline={}
    cues=[]
    for t in range(n+1):
        if t:step(c,t)
        active=marks['HIT_ON']<=t<marks['HIT_OFF']
        back=s=='DSMASH' and marks['BACK_ON']<=t<marks['BACK_OFF']
        boxes=contact(s,back) if active or back else []
        for j in range(4):
            addr=FP+0x294+0xc4*j
            assert bool(c.read(addr))==(j<len(boxes)),(s,t,j)
            if j>=len(boxes):continue
            b=boxes[j]
            assert c.read(addr+12)==b[9],(s,t,j,c.read(addr+12),b)
            assert abs(c.float_at(addr+36)-b[6])<.001,(s,t,c.float_at(addr+36),b[6])
        if boxes:timeline[t]=boxes
        if s.startswith('JAB'):assert c.read(FP+0x180)==int(s=='JAB_1' and t>=6)
        for cmd in events(s).get(t,[]):
            if cmd.startswith('SFX'):cues.append((t,'SFX',int(cmd[4:-1],16)))
            elif cmd.startswith('CREATE_GFX'):
                joint,id=map(int,cmd[11:-1].split(',')[:2])
                cues.append((t,'GFX',id,joint))
            elif cmd.startswith('SCREEN_SHAKE'):cues.append((t,'GFX',32,0))
    assert c.cues==cues,(s,c.cues,cues)
    return dict(id=a,n=n,marks=marks,contacts=timeline,cues=cues,flags=flags,callbacks=callbacks(a))
samples={s:verify(s) for s in META}
print('Verified 17 common action records and all contact and cue windows',flush=True)

def combo():
    assert rom.word(labels['Character.jab_3.table']+own*4)==0x8014f0b4
    assert rom.word(labels['Character.rapid_jab.table']+own*4)==0x8014f65c
    for send in (0,1):
        c=enter('JAB_1')
        c.write(FP+0xb18,send)
        for t in range(1,7):
            step(c,t)
            c.run(0x8014e7b0,a0=O,stop_at=0x8014ead8)
            assert (c.pc==0x8014ead8)==(t==6 and bool(send))
    c=enter('JAB_2')
    c.write(FP+0x180,1)
    for off in (0x1b4,0x1be):c.write(FP+off,0x8000,2)
    for fn in (0x8014efe0,0x8014f4ec):
        c.run(fn,a0=O)
        assert c.r[2]==0 and c.statuses==[191]
    print('Buffered two-jab link and blocked third and rapid options passed',flush=True)
combo()

def charge(s):
    charge=labels['ChargeSmashAttacks.charged_smash_fighter_array']
    c=enter(s)
    frame=META[s][2]['CHARGE']
    c.map(charge,rom.block(charge,32))
    c.write(labels['Toggles.entry_charged_smashes']+4,1)
    c.write(FP+0x1bc,0x8000,2)
    c.float_at(TOP+0x78,1)
    c.write(FP+0x78,TOP+0x1c)
    c.traps[0x8000BB04]=lambda cpu:cpu.write(TOP+0x78,cpu.r[5])
    c.traps[0x800FF278]=lambda cpu:None
    for tick in range(60):
        c.write(FP+0x1c,frame-1+tick)
        c.run(labels['ChargeSmashAttacks.smash_attack_logic'],a0=O)
        assert c.read(charge)==tick+1,(s,tick,c.read(charge))
        assert c.float_at(TOP+0x78)==int(tick==59)
    assert c.read(charge+4)==0 and c.read(FP+0x276,2)==0
    c.write(FP+0x2c,120)
    for t in range(1,META[s][2]['HIT_ON']+1):step(c,t)
    expected=round(contact(s)[0][9]*1.4)
    assert c.read(FP+0x2a0)==(expected*13+9)//10,(s,expected,c.read(FP+0x2a0))
assert rom.block(rom.word(labels['ChargeSmashAttacks.frame_table']+own*4),4)==bytes((5,4,4,0))
for s in META:
    if 'SMASH' in s:charge(s)
print('7 charge holds with clock recovery and rage passed',flush=True)

def dash():
    assert callbacks(192)==[0x800d94c4,0,0x800d8c14,0x800ddf44]
    for floor in (0,1):
        c=enter('DASH_ATTACK')
        calls=[]
        c.traps[0x8013E1C8]=lambda cpu:calls.append('wait')
        c.traps[0x800DDE50]=lambda cpu:cpu.r.__setitem__(2,floor)
        c.traps[0x8013F9E0]=lambda cpu:calls.append('fall')
        for end in (40,1,0):
            c.float_at(O+0x78,end)
            c.run(0x800D94C4,a0=O)
            assert calls==([] if end else ['wait'])
        c.run(0x800DDF44,a0=O)
        assert calls==(['wait'] if floor else ['wait','fall'])
    # Extract both carriers from the actual ROMs. No actor geometry comes from the old dash.
    sys.path.insert(0,str(ROOT/'scripts/ssb64_model'))
    import figatree as ft
    previous=AchillesRom(A03/'A03/ssb64asm_extra.z64')
    table=compiled_file_table(previous)
    old=symbols(A03/'A03/symbols.log')['Character.ACHILLES_param_array']+12*(previous.word(row(192))>>22)
    entry=table[previous.word(old)]
    raw=bytes(entry.extract('data'))
    ptr,_=ft.pointer_array(raw,entry.tbl)
    root=raw[ptr[0]:min(x for x in ptr if x and x>ptr[0])]
    current=compiled_file_table(rom)
    packet=bytes(current[rom.word(data(192))].extract('data'))
    assert root==packet[104:4*int.from_bytes(packet[6:8],'big')]==dash_root()
    main=bytes(current[rom.word(base)].extract('data'))
    attrs=rom.word(base+0x60)
    size=struct.unpack_from('>f',main,attrs)[0]
    points=distance()
    assert len(points)==41
    for face in (-1,1):
        c=kit.fixture()
        c.write(FP+0x44,face&0xffffffff)
        for off in (0x40,0x44,0x48):c.float_at(TOP+off,size)
        c.float_at(TOP+0x34,face*math.pi/2)
        events=root_fixture(kit,c,main,attrs,O=O,FP=FP,TOP=TOP,root_script=root)
        c.traps[0x800EB648]=lambda cpu:None
        hidden_transition(kit,c,FP,FLAGS)
        assert c.read(FP+0x8ec)==TRANS
        body=0x81008600
        detach_transn(kit,c,FP,TOP,body)
        c.write(TRANS+0x74,0xfeffffff)
        c.float_at(TRANS+0x7c,0.)
        c.write(TRANS+0x70,SCRIPT)
        c.write(TRANS+0x6c,AOBJS)
        total=0
        for t,x in enumerate(points):
            c.run(0x800e07d4,a0=O)
            assert abs(c.float_at(TRANS+0x24)-x)<.003
            c.run(0x800d8c14,a0=O)
            total+=face*c.float_at(FP+0x48)
            assert abs(total-x*size)<.02,(t,total,x,size)
            assert c.read(body+0x14)==TOP and not c.read(TRANS+0x10)
    print('Dash root, native travel, return and loss of floor passed',total,flush=True)
    return [round(x,4) for x in points]
def play_jabs(facing,presses,width=1):
    # Use the actual input masks and dispatcher between the animation loading boundaries.
    c=kit.fixture()
    attrs=rom.word(base+0x60)
    raw=(DEST/'main.bin').read_bytes()[attrs:attrs+840]
    addr=c.read(FP+0x9c8)
    for i in range(0,len(raw)-3,4):c.write(addr+i,struct.unpack_from('>I',raw,i)[0])
    c.write(FP+0x44,facing&0xffffffff)
    c.float_at(TOP+0x78,1.)
    c.write(FP+0x1b4,0x8000,2)
    seq=[]
    def status(cpu):
        a=cpu.r[5]
        seq.append((tick,a))
        assert a in (190,191,10),seq
        cpu.write(FP+0x24,a)
        cpu.float_at(O+0x78,0.)
        cpu.write(FP+0x180,0)
    c.traps[0x800e6f24]=status
    c.traps[0x800e0830]=lambda cpu:None
    for fn in (0x80149e24,0x80146064):c.traps[fn]=lambda cpu:cpu.r.__setitem__(2,0)
    tick=0
    c.run(0x8014ea44,a0=O)
    for tick in range(1,50):
        start,a=seq[-1]
        if a==10:break
        main,intr,physics,_=callbacks(a)
        t=tick-start
        c.float_at(O+0x78,0. if t==META['JAB_'+str(a-189)][0] else t)
        c.write(FP+0x180,int(a==190 and t>=META['JAB_1'][2]['CHAIN']))
        for off,send in [(0x1be,tick in presses),(0x1bc,any(i<=tick<i+width for i in presses)),(0x1c0,tick-width in presses)]:
            c.write(FP+off,0x8000 if send else 0,2)
        c.run(main,a0=O)
        if seq[-1][1]==a:c.run(intr,a0=O)
    assert [a for t,a in seq]==([190,10] if len(presses)==1 else [190,191,10]),seq
    return seq
for face in [-1,1]:
    for taps,width in [([0],1),([0],25),([0,5],1),([0,8],2),([0,4,7,10,13],1)]:
        print('Jab',face,taps,width,play_jabs(face,taps,width),flush=True)
travel=dash()
check.write(folder/'ground.json',dict(rom=receipt['sha256'],id=own,moves=samples,travel=travel,live=False))
