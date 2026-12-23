"""A05 combat commands. All contacts use the actual hand-local weapons."""
from aerials import *
from stage import OUT,DEST,PARENT,PREVIOUS
from scripts.build_bomberman_motion29 import digest,inventory

def read(p):return json.loads(p.read_bytes())
def save(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n',encoding='utf8',newline='\n')
base=read(PARENT/'source-manifest.json')
geo=base['geometry']
def contacts(s,second=False):
    boxes=[]
    def hit(joint,offset,r,power,theta,kb,growth,sound=5,level=2,fixed=0,pressure=0):
        boxes.append([joint,len(boxes),0,*offset,r,1,1,power,pressure,0,1,kb,fixed,growth,theta,sound,level])
    def shield(power,theta,kb,growth,fixed=0):
        shield=geo['grab']
        hit(10,shield['center'],shield['radius'],power,theta,kb,growth,0,1,fixed)
    if s=='NAIR':
        # The shield and staff share one victim list for the entire spin.
        shield(9,55,30,78)
        for y,r in [(-352,118),(-84,165),(196,132)]:
            hit(16,[0,y,0],r,9,55,30,78,5,1)
    elif s=='FAIR' and not second:
        shield(3,68,0,100,27)
    elif s=='BAIR':
        # The ferrule is the sweet spot. Never give the idle forward blade a hit.
        hit(16,[0,293,0],78,14,34,36,99,1,2,pressure=2)
        hit(16,[0,138,0],105,9,46,29,85,1)
        hit(16,[0,-14,0],86,9,46,29,85,1)
    else:
        tip,weak,angle,inner,kb,growth={
            'FAIR':(11,7,39,51,32,88),
            'UAIR':(12,8,83,89,32,87),
            'DAIR':(16,9,270,68,27,89)}[s]
        for i,b in enumerate(geo['spear']['hitboxes'][:3]):
            hit(16,b['center'],b['radius'],weak if i else tip,inner if i else angle,
                kb-4 if i else kb,growth-9 if i else growth)
    return boxes

def events(s):
    n,_,m=META[s]
    rows={}
    def emit(t,*cmd):
        assert 0<=t<n
        rows.setdefault(t,[]).extend(cmd)
    if s in LAND:
        emit(1,'CREATE_GFX(0,18,0,16,-40,17,0,22)')
        if s=='LANDING_DAIR':emit(1,'SFX(0x2B)')
        return rows
    emit(0,'FLAG(0)')
    emit(m['LAG_ON'],'FLAG(100)')
    emit(m['LAG_OFF'],'FLAG(0)')
    for second in range(2 if s=='FAIR' else 1):
        on,off=(m['POINT_ON'],m['POINT_OFF']) if second else (m['HIT_ON'],m['HIT_OFF'])
        group=contacts(s,second)
        j=group[0][0]
        offset='9,-64,0' if j==10 else '0,310,0' if s=='BAIR' else '0,-436,0'
        sound='0x2B' if j==10 else '0x43' if s in ('BAIR','DAIR') else '0x44'
        emit(on-1,f'SFX({sound})')
        emit(on,f'CREATE_GFX({j},31,{offset},4,4,4)')
        if s=='UAIR':emit(8,'CREATE_GFX(16,31,0,-436,0,4,4,4)')
        if s=='DAIR':emit(4,'CREATE_GFX(16,31,0,-436,0,4,4,4)')
        for b in group:emit(on,'HITBOX('+','.join(map(str,b))+')')
        emit(off,'END_HITBOXES()')
    return rows

def commands(s):
    lines=['    '+s.lower()+':','    Moveset.END_HITBOXES()']
    at=0
    for t,row in sorted(events(s).items()):
        if t>at:lines.append(f'    Moveset.WAIT({t-at})')
        for cmd in row:
            lines.append('    dw 0x58%06X'%int(cmd[5:-1]) if cmd.startswith('FLAG') else '    Moveset.'+cmd)
        at=t
    return '\n'.join(lines)+'\n    Moveset.END()\n'

def install():
    assert inventory(PARENT)==read(PREVIOUS/'A04/build.json')['inputs']
    motion=read(OUT/'motion.json')
    old=(PARENT/'combat_data.asm').read_text(encoding='ascii')
    prefix=old[:old.index('    nair:')]
    (DEST/'combat_data.asm').write_bytes((prefix+''.join(commands(s) for s in AIR+LAND)+'}\n').encode('ascii'))
    routes=motion['routes']
    assert set(routes)==set(motion['clips'])=={p.stem for p in (DEST/'animations').glob('*.bin')}
    for s,(n,loop,marks) in META.items():
        r=motion['clips'][s]
        assert r['report']['duration_ticks']==n and not r['report']['loop'] and dict(r['markers'])==marks
        routes[s].update(commands=events(s),action_id=ROUTES[s])
    save(DEST/'animation_sources.json',dict(schema='achilles-air-a05',bindings=routes,
        authored_source_actions={r['action']:s for s,r in routes.items()}))
    (DEST/'README.md').write_bytes(b'''# Achilles A05
Keep achilles.blend with the matching profile, animation bindings and model.
The original bronze actor uses vertex colours. Old textures remain for provenance.
See scripts/achilles/air and docs/achilles-air.md for the five attacks and landings.
Dash retains the shared native C0 movement track. All A03 specials and A04 ground
attacks and their controls remain in this package.
''')
    files={k:v for k,v in inventory(DEST).items() if k!='source-manifest.json'}
    changed={k for k in files if files[k]!=base['files'][k]}
    assert changed=={'animations/'+s+'.bin' for s in META}|{'README.md','achilles.blend','animation_sources.json','combat_data.asm'},changed
    base.update(schema='achilles-air-a05',prior=digest(PARENT/'source-manifest.json'),files=files,
                animations=motion['clips'],authored=base['authored']+list(META),
                retargeted=[s for s in base['retargeted'] if s not in META],air_actions=ROUTES,
                live_gameplay_verified=False)
    save(DEST/'source-manifest.json',base)
    print(len(files)+1,'files,',len(routes),'actions. Changed only aerials, landings and their source records.')
if __name__=='__main__':install()
