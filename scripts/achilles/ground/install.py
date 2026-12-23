"""A04. Install physical contacts on 17 common actions with their own clocks."""
from normals import *
from stage import PARENT,DEST,OUT,A03
from scripts.build_bomberman_motion29 import digest,inventory
from scripts.scorpion.dash_layout import ROOT_SHA

def read(p):return json.loads(p.read_bytes())
def save(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n',encoding='utf8',newline='\n')
def original(name):return (PARENT/name).read_text(encoding='ascii')
def write(name,s):(DEST/name).write_bytes((s.rstrip()+'\n').encode('ascii'))

base=read(PARENT/'source-manifest.json')
geo=base['geometry']
# In the packed bind, foot x is toe-ward and shin x runs toward the ankle.
# One group per strike, higher-priority tip and sole first.
def contact(s,back=False):
    def add(j,point,radius,damage,angle,kb,growth,sound,guard=0,fixed=0):
        return [j,len(boxes),0,*point,radius,1,1,damage,guard,0,1,kb,fixed,growth,angle,sound,2 if heavy else 1]
    heavy='SMASH' in s or s=='DASH_ATTACK'
    boxes=[]
    if s.startswith('FSMASH'):
        a=ANGLES[s[6:]]
        addfoot=round(33+14*a)
        boxes.append(add(23,[25,13,0],84,19,addfoot,42,102,1,6))
        boxes.append(add(21,[66,0,0],90,13,addfoot+8,35,93,1,2))
        return boxes
    if back or s.startswith('FTILT') or s in ('JAB_2','USMASH','DTILT'):
        if back:tip,shaft,theta,kb,growth=15,11,32,37,96
        elif s=='JAB_2':tip,shaft,theta,kb,growth=7,5,45,34,80
        elif s=='DTILT':tip,shaft,theta,kb,growth=8,5,80,34,69
        elif s=='USMASH':tip,shaft,theta,kb,growth=17,12,86,38,99
        else:tip,shaft,theta,kb,growth=10,6,round(38+12*ANGLES[s[5:]]),29,84
        for j,b in enumerate(geo['spear']['hitboxes']):
            boxes.append(add(16,b['center'],b['radius'],shaft if j else tip,theta,kb-4 if j else kb,growth-9 if j else growth,5))
        return boxes
    shield={
        'JAB_1':(3,70,0,100,0,24),
        'DASH_ATTACK':(12,46,38,83,4,0),
        'UTILT':(9,92,35,73,0,0),
        'DSMASH':(14,31,39,95,4,0)}
    power,theta,kb,growth,pressure,fixed=shield[s]
    b=geo['grab']
    boxes.append(add(10,b['center'],b['radius'],power,theta,kb,growth,0,pressure,fixed))
    return boxes

def events(s):
    n,_,marks=META[s]
    rows={}
    on=marks['HIT_ON']
    def emit(t,cmd):
        assert 0<=t<n
        rows.setdefault(t,[]).append(cmd)
    def spark(t,j):
        xyz={10:'9,-64,0',16:'0,-436,0',23:'25,26,0'}[j]
        emit(t,f'CREATE_GFX({j},31,{xyz},4,4,4)')
    def dust(t,z):emit(t,f'CREATE_GFX(0,18,0,18,{z},16,0,26)')
    if s.startswith('JAB'):emit(0,'FLAG(0)')
    if s=='JAB_1':emit(marks['CHAIN'],'FLAG(1)')
    if 'CHARGE' in marks:
        spark(marks['CHARGE']-1,contact(s)[0][0])
        emit(marks['CHARGE']-1,'SFX(0x2B)')
    if s=='DASH_ATTACK':
        dust(2,-108)
        dust(11,103)
        dust(18,158)
    if s.startswith('FSMASH'):
        dust(on-1,-129)
        dust(23,156)
    if s=='DSMASH':dust(on,320)
    for back in range(2 if s=='DSMASH' else 1):
        start,stop=(marks['BACK_ON'],marks['BACK_OFF']) if back else (on,marks['HIT_OFF'])
        boxes=contact(s,back)
        bone=boxes[0][0]
        sound='0x43' if 'SMASH' in s else '0x44' if bone==16 else '0x2B'
        emit(start-(2 if 'SMASH' in s else 1),f'SFX({sound})')
        if 'SMASH' in s or s=='DASH_ATTACK':spark(start,bone)
        if s.startswith('FSMASH') or s=='DSMASH' and not back:emit(start,'SCREEN_SHAKE(0)')
        for b in boxes:emit(start,'HITBOX('+','.join(map(str,b))+')')
        emit(stop,'END_HITBOXES()')
    return rows

def script(s):
    rows=['    '+s.lower()+':','    Moveset.END_HITBOXES()']
    tick=0
    for t,events_at in sorted(events(s).items()):
        if t>tick:rows.append(f'    Moveset.WAIT({t-tick})')
        for e in events_at:
            rows.append('    dw 0x5800000'+e[5] if e.startswith('FLAG') else '    Moveset.'+e)
        tick=t
    return '\n'.join(rows)+'\n    Moveset.END()\n'

def route(s):
    scope='AchillesCombatData' if 'SMASH' in s else 'AchillesAttacksData'
    flags='0x40000001' if s=='DASH_ATTACK' else '0x1'
    return f'Character.edit_action_parameters(ACHILLES, 0x{ROUTES[s]:X}, File.ACHILLES_ANIM_{s}, {scope}.{s.lower()}, {flags})\n'

def install():
    assert inventory(PARENT)==read(A03/'A03/build.json')['inputs']
    motion=read(OUT/'motion.json')
    attacks=[s for s in META if 'SMASH' not in s]
    smashes=[s for s in META if 'SMASH' in s]
    def group(slots,fn):return ''.join(fn(s) for s in slots)
    old=original('AchillesAttacks.asm')
    write('AchillesAttacks.asm','// A04. Native common actions, one follow-up, C0 hidden displacement.\n'+
        'include "./attacks_data.asm"\n'+group(attacks,route)+old[old.index('Character.table_patch_start'):])
    write('attacks_data.asm','scope AchillesAttacksData {\n'+group(attacks,script)+'}\n')
    old=original('AchillesCombat.asm')
    charge=','.join(str(META[s][2]['CHARGE']) for s in ('FSMASH','USMASH','DSMASH'))
    write('AchillesCombat.asm','// A04. Hold the knee, the low scoop or the raised disc.\n'+
        old[old.index('include'):old.index('Character.edit_action_parameters')].replace('10,8,10,0',charge+',0')+
        group(smashes,route)+old[old.index('Character.edit_action_parameters(ACHILLES, Action.AttackAirN'):])
    old=original('combat_data.asm')
    write('combat_data.asm','scope AchillesCombatData {\n'+group(smashes,script)+old[old.index('    nair:'):])
    for key in ('profile.json','main.bin','character.bin','moves_data.asm','recovery_data.asm','AchillesStrength.asm'):
        assert digest(DEST/key)==digest(PARENT/key)
    routes=motion['routes']
    assert set(routes)==set(motion['clips'])=={p.stem for p in (DEST/'animations').glob('*.bin')}
    for s,(n,loop,marks) in META.items():
        r=motion['clips'][s]
        assert r['report']['duration_ticks']==n and not r['report']['loop'] and dict(r['markers'])==marks
        routes[s].update(commands=events(s),action_id=ROUTES[s])
    routes['DASH_ATTACK']['native_root_sha256']=ROOT_SHA
    save(DEST/'animation_sources.json',dict(schema='achilles-ground-a04',bindings=routes,
        authored_source_actions={r['action']:s for s,r in routes.items()}))
    write('README.md','''# Achilles A04
Use achilles.blend with its matching profile and bindings. The model uses vertex colours.
The old textures and licence stay for provenance. Ground attacks use their own 17 actions.
Dash attack retains the 48-byte native C0 travel track shared by the earlier base fighter.
See scripts/achilles/ground and docs/achilles-ground.md for sources and checks.''')
    files={k:v for k,v in inventory(DEST).items() if k!='source-manifest.json'}
    base.update(schema='achilles-ground-a04',prior=digest(PARENT/'source-manifest.json'),files=files,
                animations=motion['clips'],authored=base['authored']+list(META),
                retargeted=[s for s in base['retargeted'] if s not in META],ground_actions=ROUTES,
                dash_carrier_sha256=ROOT_SHA,live_gameplay_verified=False)
    save(DEST/'source-manifest.json',base)
    print('Matched',len(files)+1,'files,',len(routes),'actions')
if __name__=='__main__':install()
