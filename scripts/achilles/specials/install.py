"""Install the A03 moves against the A02 profile, local shield and spear bounds."""
from actions import *
from setup_pass import HERE,OUT,DEST,PARENT
from scripts.build_bomberman_motion29 import digest,inventory
import math,re

def read(p):return json.loads(p.read_bytes())
def save(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n',encoding='utf8',newline='\n')
def original(name):return (PARENT/name).read_text(encoding='ascii')
def write(name,s):(DEST/name).write_bytes((s.rstrip()+'\n').encode('ascii'))
def fragment(name):return (HERE/(name+'.asm')).read_text(encoding='ascii').strip('\n')+'\n'
def between(text,start,stop,insert,after=''):
    i=text.index(start,text.index(after))
    j=text.index(stop,i)
    return text[:i]+insert+text[j:]

base=read(PARENT/'source-manifest.json')
geo=base['geometry']
shield=geo['shield']
spears=geo['spear']['hitboxes']
assert len(spears)==4 and spears[0]['center']==[0,-413,0] and shield['center']==[9,-32,0]
def duration(k):return TIMES[k][0]
def at(k,mark):return TIMES[k][1][mark]

def runtime():
    main=original('main.asm').splitlines()
    links={}
    for i,line in enumerate(main):
        name=re.search(r'File\.ACHILLES_ANIM_(\w+), AchillesMovesData\.\w+',line)
        if not name:continue
        slot=name[1]
        if slot.startswith('SPEAR_RELEASE'):
            level=next(j for j,band in enumerate(BANDS) if 'SPEAR_'+band+'_' in line)
            slot=slot.replace('SPEAR_RELEASE',LEVELS[level])
        assert slot in META and slot not in links
        links[slot]=slot.lower()
        main[i]=line[:name.start()]+f'File.ACHILLES_ANIM_{slot}, AchillesMovesData.{slot.lower()}'+line[name.end():]
    assert len(links)==14
    main[0]='// Achilles A03. Three specials on the original A02 body and item sockets.'
    write('main.asm','\n'.join(main))
    s=original('AchillesSpecials.asm')
    s=between(s,'    scope physics_:','    scope collision_:',fragment('stride'))
    s=between(s,'        jal ended_','        beqz v0,_end','''        lw t0,0x84(a0)
        lw t1,CHARGE(t0)
        sltiu t2,t1,AchillesMovesData.CHARGE_MIDDLE
        bnez t2,_check
        lli a1,AchillesMovesData.TAP_DURATION
        sltiu t2,t1,AchillesMovesData.CHARGE_FULL
        bnez t2,_check
        lli a1,AchillesMovesData.DRIVE_DURATION
        lli a1,AchillesMovesData.FURY_DURATION
        _check:
        jal ended_
        nop
''','    scope release_main_:')
    # The attack keeps its clock across a ledge. Never carry the lunge into freefall.
    s=between(s,'        lw t0,0x18(sp)','        _end:','''        lw t0,0x18(sp)
        lw a0,0x84(t0)
        sw r0,0x60(a0)
        jal 0x800DEEC8
        sw r0,0x48(a0)
''','    scope depart_:')
    write('AchillesSpecials.asm',s.replace('No armor/effects.','Armour grants no invincibility.'))
    s=original('AchillesRecovery.asm')
    s=s.replace('lui t0,0x40C0 //6','lui t0,0x40A0 // launch on 5')
    assert at('USP','LAUNCH')==5 and duration('USP')==38
    s=between(s,'        lw t1,0x44(t0)','        lw t1,0x14C(t0)',fragment('launch'),'    scope launch_:')
    s=between(s,'        lli a1,Action.LandingSpecial','        _end:','''        or a1,r0,r0
        jal 0x80142E3C // native special-landing entry, reset interrupt permission
        lui a2,0x3F80
''','    scope land_:')
    write('AchillesRecovery.asm',s)
    s=original('AchillesStrength.asm')
    s=between(s,'        slti t5,t4,AchillesMovesData.ANGER_FIRST','        mtc1 a1,f4','''        blez t4,_restore
        nop
        slti t5,t4,121
        bnez t5,_scale
        nop
        lli t4,120
        _scale:
        addiu t4,t4,400
        mtc1 t4,f6
        cvt.s.w f6,f6
        lui t7,0x43C8 // 400.0
        mtc1 t7,f8
        div.s f6,f6,f8
''')
    s=between(s,'    scope tier_:','    scope initial_script_:',fragment('pulse'))
    s=s.replace('jal tier_','jal pulse_')
    s=between(s,'        sll t1,v0,2','        lbu t1,0xA88(t0)','        sw v0,0xA68(t0)\n')
    write('AchillesStrength.asm',s.replace('Original gamekorp texture bytes and every shared/costume palette stay intact.', 'Respect native flashes. Apply the multiplier only before stale processing.'))

def hit(joint,index,box,power,angle,base,growth,fixed=0,pressure=0,sfx=5):
    params=(joint,index,0,*box['center'],box['radius'],1,1,power,pressure,0,1,base,fixed,growth,angle,sfx,2)
    return 'HITBOX('+','.join(map(str,params))+')'

def events(slot):
    name,ga=slot.rsplit('_',1)
    air=ga=='AIR'
    n,marks=TIMES[name]
    rows={}
    def emit(frame,*cmds):
        assert 0<=frame<n
        rows.setdefault(frame,[]).extend(cmds)
    def cue(t,bone=16):
        x,y,z=(0,-436,0) if bone==16 else (9,-64,0)
        emit(t,f'CREATE_GFX({bone},31,{x},{y},{z},4,4,4)')
    def dust(t):
        if not air:emit(t,'CREATE_GFX(0,18,0,20,-105,20,0,25)')
    def stab(t,tip,shaft,angle,bkb,growth,pressure=0):
        for j,box in enumerate(spears):
            a=angle if not j else (55 if angle==275 else angle+4)
            emit(t,hit(16,j,box,tip if not j else shaft,a,bkb if not j else bkb-6,growth if not j else growth-12,pressure=pressure))
    if name=='SPEAR_HOLD':
        # One-shot cue. Native looping animation and command wait clocks are independent.
        emit(MID-1,'SFX(0x528)')
        cue(MID-1)
    elif name=='SPEAR_WIND':
        emit(1,'SFX(0x2B)')
    elif name in LEVELS:
        k=LEVELS.index(name)
        t=marks['HIT_ON']
        emit(0,('SFX(0x45)','SFX(0x44)','SFX(0x43)')[k])
        if k:cue(1)
        if k==2:emit(1,'SFX(0x528)')
        dust(2)
        if k:cue(t)
        if k==2:emit(t,'SCREEN_SHAKE(0)')
        stab(t,(10,16,23)[k],(6,10,14)[k],275 if k==2 and air else (45,39,34)[k],
             (28,34,39)[k],(78,88,97)[k],(0,2,5)[k])
    elif name=='SHIELD':
        cue(marks['REFLECT_ON'],10)
        emit(3,'SFX(0x2B)')
        dust(4)
        emit(marks['HIT_ON'],hit(10,0,geo['grab'],6,72,44,57,sfx=0))
    elif name=='SHIELD_REACT':
        cue(0,10)
        emit(0,'SFX(0x528)')
        dust(3)
        emit(4,'SFX(0x44)')
        cue(5)
        stab(marks['HIT_ON'],15,10,49,41,88,2)
    elif name=='USP':
        emit(3,'SFX(0x2B)')
        t=marks['SCOOP']
        cue(t,10)
        emit(t,hit(10,0,geo['grab'],4,82,0,100,fixed=54,sfx=0))
        dust(marks['LAUNCH'])
        emit(marks['SCOOP_OFF'],'END_HITBOXES()','SFX(0x43)')
        cue(marks['HIT_ON'])
        stab(marks['HIT_ON'],13,9,79,44,96)
        cue(12)
    else:raise ValueError(name)
    if 'HIT_OFF' in marks:emit(marks['HIT_OFF'],'END_HITBOXES()')
    return rows

def script(slot):
    rows=['    '+slot.lower()+':','    Moveset.END_HITBOXES()']
    tick=0
    for f,cmds in sorted(events(slot).items()):
        if f>tick:rows.append(f'    Moveset.WAIT({f-tick})')
        rows.extend('    Moveset.'+cmd for cmd in cmds)
        tick=f
    return '\n'.join(rows)+'\n    Moveset.END()\n'

def commands():
    constants=dict(WIND_DURATION=duration('SPEAR_WIND'),MAX_CHARGE=MAX,CHARGE_MIDDLE=MID,CHARGE_FULL=MAX,
        TAP_DURATION=duration(LEVELS[0]),DRIVE_DURATION=duration(LEVELS[1]),FURY_DURATION=duration(LEVELS[2]),
        SHIELD_DURATION=duration('SHIELD'),REFLECT_ON=at('SHIELD','REFLECT_ON'),REFLECT_OFF=at('SHIELD','REFLECT_OFF'),
        REACT_DURATION=duration('SHIELD_REACT'),REACT_OFF=at('SHIELD_REACT','REFLECT_OFF'))
    s='// A03. Contact geometry is packed hand-local. Level clues live in the move scripts.\nscope AchillesMovesData {\n'
    s+=''.join(f'    constant {key}({value})\n' for key,value in constants.items())
    s+='    OS.align(4)\n    pulse_alpha:\n'
    for pct in range(121):
        row=[round((89+43*(.5-.5*math.cos(tau*t/16)))*pct/120) for t in range(16)]
        s+='    db '+','.join(map(str,row))+'\n'
    old=original('moves_data.asm')
    s+=old[old.index('    empty_moveset:'):old.index('    spear_level_0:')]
    s+=''.join(script(k) for k in META if not k.startswith('USP'))+'}\n'
    write('moves_data.asm',s)
    r=original('recovery_data.asm')
    write('recovery_data.asm',between(r,'    usp_ground:','    fall_special:',script('USP_GROUND')+script('USP_AIR')))
    for key in ('attacks_data.asm','combat_data.asm','profile.json','main.bin','character.bin'):
        assert digest(DEST/key)==digest(PARENT/key)

def install():
    motion=read(OUT/'motion.json')
    assert inventory(PARENT)==read(setup_pass.A02/'A02/build.json')['inputs']
    for s,(n,loop,marks) in META.items():
        r=motion['clips'][s]
        assert r['report']['duration_ticks']==n and r['report']['loop']==loop and dict(r['markers'])==marks
    runtime()
    commands()
    routes=motion['routes']
    assert set(routes)==set(motion['clips'])=={p.stem for p in (DEST/'animations').glob('*.bin')}
    for s in META:routes[s]['commands']=events(s)
    save(DEST/'animation_sources.json',dict(schema='achilles-specials-a03',bindings=routes,
        authored_source_actions={r['action']:s for s,r in routes.items()}))
    write('README.md','''# Achilles A03
Original bronze fighter with the winged spear on a Greek key shield. Use achilles.blend
and the matching profile and bindings. The older texture files and licence are kept for
provenance. The current model uses vertex colours. The source recipe lives in
scripts/achilles/specials. See docs/achilles-specials.md for clocks and manual checks.''')
    files={k:v for k,v in inventory(DEST).items() if k!='source-manifest.json'}
    base.update(schema='achilles-specials-a03',prior=digest(PARENT/'source-manifest.json'),
        files=files,animations=motion['clips'],authored=base['authored']+list(META),
        retargeted=[s for s in base['retargeted'] if s not in META],specials=list(META),
        rage=dict(cap=120,denominator=400,rounding='up before staling'),live_gameplay_verified=False)
    save(DEST/'source-manifest.json',base)
    print('Sealed',len(files)+1,'files with',len(routes),'actions.')
if __name__=='__main__':install()
