"""Offline player-level checks using the assembled callbacks and native command interpreter."""
from actions import *
from setup_pass import OUT,DEST
import check
import re,sys,math
sys.path.insert(0,str(ROOT/'tests'))
import test_achilles_recovery as rec
from test_achilles_signatures import AchillesCompiledTests,AchillesRom,O,FP,TOP,ATTR,HAND,OTHER,symbols
from scripts.build_bomberman_motion29 import inventory,digest
from install import events

# Also exercise the same special callbacks in later scoped builds.
if any(f'--{k}' in sys.argv for k in ('ground','air','throws','fury','polish')):
    OUT=check.OUT=OUT.parent/('polish' if '--polish' in sys.argv else 'fury' if '--fury' in sys.argv else 'throws' if '--throws' in sys.argv else 'air' if '--air' in sys.argv else 'ground')
    check.WORK=OUT/'workspace'
    DEST=check.DEST=check.WORK/'extra_characters/Achilles'
    check.info=check.read(DEST/'source-manifest.json')
folder=OUT/sys.argv[1]
if 'verify' in sys.argv:check.verify(folder)
receipt=check.read(folder/'build.json')
assert inventory(DEST)==receipt['inputs'] and digest(folder/'ssb64asm_extra.z64')==receipt['sha256']
rom=AchillesRom(folder/'ssb64asm_extra.z64')
labels=symbols(folder/'symbols.log')
files={k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',(folder/'File.asm').read_text())}
own=rom.fighter_id(labels['Character.ACHILLES_character_struct'])
assert own==int(receipt['id'],16)
kit=AchillesCompiledTests()
r=rec.AchillesRecoveryCompiledTests()
for obj in (kit,r):
    obj.rom,obj.labels,obj.own_id,obj.package,obj.manifest=rom,labels,own,DEST,check.info
kit.reflector=labels['AchillesMovesData.shield_reflector']
actions={}
table=labels['Character.ACHILLES_action_array']
for s in META:
    fid=files['ACHILLES_ANIM_'+s]
    name=s.rsplit('_',1)[0]
    scope='AchillesRecoveryData.' if name=='USP' else 'AchillesMovesData.'
    script=labels[scope+s.lower()]
    for i in range(64):
        addr=table+i*20
        idx=rom.word(addr)>>22
        if idx>400:continue
        row=labels['Character.ACHILLES_param_array']+idx*12
        if rom.word(row)!=fid:continue
        assert rom.word(row+4)==script and rom.word(row+8)==1
        cb=('AchillesRecovery.main_' if name=='USP' else 'AchillesSpecials.'+{
            'SPEAR_WIND':'wind_main_','SPEAR_HOLD':'hold_main_','SHIELD':'shield_main_','SHIELD_REACT':'shield_main_'}.get(name,'release_main_'))
        assert rom.word(addr+4)==labels[cb]
        assert s not in actions
        actions[s]=i+0xdc
    assert s in actions,s
print('Verified',len(actions),'special motion/command/callback triples',flush=True)

def actor(ga=0,lr=1):
    c=r.fixture()
    c.write(FP+0x14c,ga)
    c.write(FP+0x44,lr & 0xffffffff)
    c.float_at(FP+0xfc,1.)
    c.cues=[]
    def sound(cpu):
        c.cues.append((c.float_at(O+0x78),'SFX',cpu.r[4]))
        cpu.r[2]=0
    def effect(cpu):
        c.cues.append((c.float_at(O+0x78),'GFX',cpu.r[5],cpu.r[6]))
        cpu.r[2]=0
    c.traps[0x800269C0]=sound
    c.traps[0x800EABDC]=effect
    return c
def tick(c,t,callback=True):
    c.float_at(O+0x78,t)
    c.write(FP+0x1c,t)
    c.run(0x800E02A8,a0=O)
    if callback:c.run(c.read(FP+0x9D4),a0=O)

samples={}
for s,(n,loop,marks) in META.items():
    c=actor(int(s.endswith('AIR')))
    c.r[4:7]=[O,actions[s],0]
    c.traps[0x800E6F24](c)
    hits=[]
    for t in range(n):
        if t:tick(c,t,False)
        if c.read(FP+0x294):hits.append([t,c.read(FP+0x2a0)])
    expected=[]
    cues=[]
    for t,cmds in sorted(events(s).items()):
        for cmd in cmds:
            if cmd.startswith('HITBOX'):
                args=list(map(int,cmd[7:-1].split(',')))
                if args[1]==0:
                    off=marks['SCOOP_OFF'] if 'SCOOP' in marks and marks['SCOOP']==t else marks['HIT_OFF']
                    expected.extend([[k,args[9]] for k in range(t,off)])
            if cmd.startswith('SFX'):cues.append((t,'SFX',int(cmd[4:-1],16)))
            if cmd.startswith('CREATE_GFX'):
                joint,id=map(int,cmd[11:-1].split(',')[:2])
                cues.append((t,'GFX',id,joint))
            if cmd.startswith('SCREEN_SHAKE'):cues.append((t,'GFX',32,0))
    assert hits==expected,(s,hits,expected)
    assert c.cues==cues,(s,c.cues,cues)
    samples[s]=dict(damage=hits,cues=c.cues)
print('Native command windows and AV requests passed',flush=True)

def charged(ga,lr,hold):
    c=actor(ga,lr)
    phase='AIR' if ga else 'GROUND'
    c.run(kit.label('spear_'+phase.lower()+'_'),a0=O)
    for t in range(1,6):
        if hold==0:c.write(FP+0x1bc,0 if t==2 else 0x4000,2)
        tick(c,t)
    if hold:
        assert c.read(FP+0x24)==actions['SPEAR_HOLD_'+phase]
        for t in range(1,hold+1):
            tick(c,t)
            if t<MAX:
                c.run(kit.label('hold_main_'),a0=O)
                assert c.read(FP+0x17c)==t
        if hold<MAX:
            c.write(FP+0x1bc,0,2)
            tick(c,hold+1)
    s=LEVELS[int(hold>=MID)+int(hold>=MAX)]+'_'+phase
    assert c.read(FP+0x24)==actions[s],(s,c.statuses)
    return c,s

distances={}
for ga in (0,1):
    for lr in (1,-1):
        for h in (0,1,11,12,24,25):
            c,s=charged(ga,lr,h)
            distance=0
            n=META[s][0]
            for t in range(1,n):
                tick(c,t)
                c.run(kit.label('physics_'),a0=O)
                assert c.read(FP+0x24)==actions[s]
                if not ga:distance+=lr*c.float_at(FP+0x48)
            if not ga:
                assert distance==[144,336,576][int(h>=MID)+int(h>=MAX)],(s,distance)
                distances[s]=distance
            tick(c,n)
            assert c.read(FP+0x24)==(0x1d if ga else 0xe)
            assert c.read(FP+0x17c)==0
c,s=charged(0,1,25)
for t in range(1,5):tick(c,t)
c.run(kit.label('physics_'),a0=O)
c.run(kit.label('depart_'),a0=O)
assert c.float_at(FP+0x48)==0 and c.read(FP+0x14c)==1
c.run(kit.label('land_'),a0=O)
assert c.float_at(O+0x78)==4 and c.read(FP+0x24)==actions[s]
print('Charge, floor loss and distance',distances,flush=True)

for ga in (0,1):
    side='AIR' if ga else 'GROUND'
    for t0 in (1,2,4,12,13):
        c=actor(ga)
        c.run(kit.label('shield_'+side.lower()+'_'),a0=O)
        for t in range(1,t0+1):tick(c,t)
        on=2<=t0<13
        assert bool(c.read(FP+0x18c)&0x04000000)==on
        c.write(FP+0x7d8,81)
        c.run(kit.label('reflect_react_'),a0=O)
        assert c.read(FP+0x24)==actions['SHIELD_'+side]
        c.write(FP+0x7d8,0)
        c.run(kit.label('reflect_react_'),a0=O)
        if on:
            assert c.read(FP+0x24)==actions['SHIELD_REACT_'+side]
            for t in range(1,22):
                tick(c,t)
                if t==1:c.run(kit.label('reflect_react_'),a0=O)
                assert bool(c.read(FP+0x18c)&0x04000000)==(t<4)
            assert len(c.statuses)==3 and c.read(FP+0x850)==0
        else:assert c.read(FP+0x24)==actions['SHIELD_'+side]
    c=actor(ga)
    c.run(kit.label('shield_'+side.lower()+'_'),a0=O)
    for t in range(1,5):tick(c,t)
    c.r[4]=O
    c.traps[0x800DEE54](c)
    assert not c.read(FP+0x850) and not c.read(FP+0x294)
kit.test_native_shield_sphere_collision_includes_actual_scaled_mesh_and_rejects_far_point()
kit.test_native_reflector_stat_transfers_actual_owner_and_records_overload()
kit.test_real_none_reflected_direction_uses_actor_facing_without_custom_override()
print('Shield contacts, reflection, overload, single riposte, interruption passed',flush=True)

for ga in (0,1):
    for lr in (-1,1):
        for stick,x,y in [(-24,12,88),(-23,32,82),(0,32,82),(23,32,82),(24,54,74)]:
            c=actor(ga,lr)
            c.write(FP+0x1c2,stick*lr&255,1)
            c.run(r.label('air_' if ga else 'ground_'),a0=O)
            for t in range(1,6):tick(c,t)
            assert c.read(FP+0x148,1)==2 and c.read(FP+0x14c)==1
            assert (c.float_at(FP+0x48),c.float_at(FP+0x4c))==(x*lr,y)
            c.float_at(FP+0x4c,17)
            c.run(r.label('main_'),a0=O)
            assert c.float_at(FP+0x4c)==17
            c.write(FP+0xb18,0x12345678)
            c.run(r.label('land_'),a0=O)
            assert c.read(FP+0xb18)==0 and c.read(FP+0x24)==59 and c.read(FP+0x148,1)==0
c=actor(1)
c.run(r.label('air_'),a0=O)
for t in range(1,39):tick(c,t)
assert c.read(FP+0x24)==58 and c.read(FP+0x148,1)==2
print('Steering, landing and helpless passed',flush=True)

c=kit.fixture()
for hp in [*range(121),155,999]:
    c.write(FP+0x2c,hp)
    for base in (4,6,9,10,13,14,15,16,20,23):
        c.r[4:8]=[0,base,0,123]
        c.run(0x800EA54C)
        assert c.r[2]==base+(base*min(hp,120)+399)//400,(hp,base,c.r[2])
pulse={}
for hp in (0,20,40,80,90,120,180):
    c=kit.fixture()
    c.map(0x8003cb30,bytes(4))
    c.write(FP+0x2c,hp)
    c.write(FP+0xa68,0x01020304)
    c.write(FP+0xa88,0x24,1)
    seen=[]
    c.traps[0x800F293C]=lambda cpu:seen.append(cpu.read(FP+0xa68))
    for t in range(64):
        c.write(0x8003cb30,t)
        c.run(labels['AchillesStrength.display_'],a0=O)
        assert (c.read(FP+0xa68),c.read(FP+0xa88,1))==(0x01020304,0x24)
    pulse[hp]=[k&255 for k in seen]
    if hp:assert max(pulse[hp])>min(pulse[hp]) and all(k>>8==0xf51c0a for k in seen)
    else:assert set(seen)=={0x01020304}
    c.write(FP+0xa88,0x80,1)
    c.run(labels['AchillesStrength.display_'],a0=O)
    assert seen[-1]==0x01020304
assert pulse[120]==pulse[180]
print('Rage scaling, pulse and native overlay priority passed')
check.write(folder/'specials.json',dict(rom=receipt['sha256'],id=hex(own),actions=actions,events=samples,
           ground_distance=distances,tint=pulse,live=False))
