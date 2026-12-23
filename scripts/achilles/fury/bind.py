"""Install the six authored clips. Keep all entry callbacks and native clocks."""
from perform import *
from stage import OUT,DEST,PARENT,PREVIOUS
from scripts.build_bomberman_motion29 import digest,inventory
from scripts.scorpion.entrance_runtime import begin_body

def read(p):return json.loads(p.read_bytes())
def save(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n',encoding='utf8',newline='\n')
ENTRIES={'ENTRY_START':[0xe0,0xe1],'ENTRY_END':[0xe2,0xe3]}
MENU={f'WIN_{i}':i for i in range(1,4)}
FLAGS=0x40000001
RING=0x5bb  # Existing metal parry sound, audio only.
def events(slot):
    if slot=='ENTRY_START':
        return {1:['SET_FLAG(2)'],19:['SFX(0x2B)','CREATE_GFX(0,18,0,18,94,20,0,32)'],
                25:['CREATE_GFX(0,18,0,18,-106,16,0,30)']}
    if slot=='ENTRY_END':return {5:['SFX(0x44)']}
    if slot!='TAUNT':return {}
    out={}
    for t,p in zip(KNOCKS,(DRUM,DRUM,LAST)):
        y=round(9-143*cos(p[26]))
        x=round(143*sin(p[26]))
        out[t]=[f'SFX(0x{RING:X})',f'CREATE_GFX(10,31,{y},-31,{x},3,3,3)']
    out[38]=['SFX(0x43)']
    out[51]=['SFX(0x44)']
    return out

def identity():
    text=['// Achilles A07. Entry uses the saved spawn and LR without a vehicle.',
        'scope AchillesIdentity {','    scope begin_: {',begin_body('Character.id.ACHILLES').rstrip(),
        '    }','    OS.align(4)','    quiet:','    Moveset.END()']
    for s in [*ENTRIES,'TAUNT']:
        text.append(f'    {s.lower()}:')
        for t,cmds in sorted(events(s).items()):
            text.append(f'    Moveset.AFTER({t})')
            text.extend('    Moveset.'+cmd for cmd in cmds)
        text.append('    Moveset.END()')
    text+=['}','Character.edit_action_parameters(ACHILLES, Action.Idle, File.ACHILLES_ANIM_IDLE, AchillesIdentity.quiet, 0)',
        'Character.edit_action_parameters(ACHILLES, Action.Taunt, File.ACHILLES_ANIM_TAUNT, AchillesIdentity.taunt, 0)']
    for s,ids in ENTRIES.items():
        for a in ids:
            text.append(f'Character.edit_action_parameters(ACHILLES, 0x{a:X}, File.ACHILLES_ANIM_{s}, AchillesIdentity.{s.lower()}, 0x{FLAGS:X})')
    text+=['Character.table_patch_start(entry_script, Character.id.ACHILLES, 0x4)',
        'dw AchillesIdentity.begin_','OS.patch_end()']
    for s,index in MENU.items():
        text.append(f'Character.edit_menu_action_parameters(ACHILLES, {index}, File.ACHILLES_ANIM_{s}, AchillesIdentity.quiet, 1)')
    return '\n'.join(text)+'\n'

def install():
    assert inventory(PARENT)==read(PREVIOUS/'A06b/build.json')['inputs']
    motion=read(OUT/'motion.json')
    base=read(PARENT/'source-manifest.json')
    (DEST/'AchillesIdentity.asm').write_bytes(identity().encode('ascii'))
    routes=motion['routes']
    assert set(routes)==set(motion['clips'])=={p.stem for p in (DEST/'animations').glob('*.bin')}
    for s,(n,loop,marks) in META.items():
        clip=motion['clips'][s]
        assert clip['report']['duration_ticks']==n and clip['report']['loop']==loop and dict(clip['markers'])==marks
        routes[s].update(commands=events(s))
        if s in MENU:routes[s].update(menu_action=MENU[s],native_flags=1)
        elif s in ENTRIES:routes[s].update(action_ids=ENTRIES[s],native_flags=FLAGS)
        else:routes[s].update(action_id=0xbd,native_flags=0)
    save(DEST/'animation_sources.json',dict(schema='achilles-fury-a07',bindings=routes,
        authored_source_actions={r['action']:s for s,r in routes.items()}))
    (DEST/'README.md').write_bytes(b'''# Achilles A07
Keep achilles.blend, its rig profile, bindings and exports together. The bronze
actor uses vertex colours. Old textures remain for provenance. GRAB_WAIT is the
terminal GRAB_PULL pose. ENTRY_START and ENTRY_END have neutral native roots.
Victory slots 1 to 3 hold their last pose. See scripts/achilles/fury and
docs/achilles-fury.md for the performance pass and build checks.
''')
    files={k:v for k,v in inventory(DEST).items() if k!='source-manifest.json'}
    changed={k for k in files.keys()|base['files'].keys() if files.get(k)!=base['files'].get(k)}
    assert changed=={'animations/'+s+'.bin' for s in META}|{'README.md','achilles.blend',
            'animation_sources.json','AchillesIdentity.asm'},changed
    base.update(schema='achilles-fury-a07',prior=digest(PARENT/'source-manifest.json'),files=files,
            animations=motion['clips'],authored=list(dict.fromkeys(base['authored']+list(META))),
            retargeted=[s for s in base['retargeted'] if s not in META],entrance_tracks=list(ENTRIES),
            live_gameplay_verified=False)
    save(DEST/'source-manifest.json',base)
    print('Matched',len(files)+1,'files and',len(routes),'actions')
if __name__=='__main__':install()
