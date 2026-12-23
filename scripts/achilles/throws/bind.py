"""Install A06 ordinary grab/throw bindings in the staged fighter only."""
from clinch import *
from stage import OUT,DEST,PARENT,PREVIOUS
from scripts.build_bomberman_motion29 import digest,inventory

def read(p):return json.loads(p.read_bytes())
def save(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n',encoding='utf8',newline='\n')
base=read(PARENT/'source-manifest.json')
def events(slot):
    q={}
    def at(t,*cmds):q.setdefault(t,[]).extend(cmds)
    marks=META[slot][2]
    at(0,'END_HITBOXES()')
    if slot.startswith('THROW'):
        at(0,'THROW_DATA('+slot.lower()+'_descriptor)')
        t=marks['RELEASE']
        at(marks['LOAD'],'SFX(0x44)')
        at(t,'SFX(0x2B)','CREATE_GFX(10,31,9,-64,0,4,4,4)',
            'dw 0x5C00000'+('1' if slot=='THROW_F' else '2'))
    else:at(0,'THROW_DATA(abort_descriptor)')
    if slot=='GRAB':
        b=base['geometry']['grab']
        at(marks['SEARCH_ON']-1,'SFX(0x44)')
        at(marks['SEARCH_ON'],'HITBOX(10,0,0,%d,%d,%d,%d,1,1,0,0,0,0,0,0,100,281,0,1)'%(*b['center'],b['radius']))
        at(marks['SEARCH_OFF'],'END_HITBOXES()')
    if slot=='GRAB_PULL':
        at(3,'SFX(0x2B)','CREATE_GFX(10,31,9,-64,0,4,4,4)')
    return q

def data():
    source=(PARENT/'recovery_data.asm').read_text(encoding='ascii')
    lines=[source.split('    grab:')[0].rstrip()]
    for slot in META:
        lines.append('    '+slot.lower()+':')
        prev=0
        for t,cmds in sorted(events(slot).items()):
            if t>prev:lines.append(f'    Moveset.WAIT({t-prev})')
            lines.extend('    '+('' if c.startswith('dw ') else 'Moveset.')+c for c in cmds)
            prev=t
        lines.append('    Moveset.END()')
    abort='    dw -1,0,361,0,0,20,0'
    lines.extend(['    abort_descriptor:',abort,abort])
    for slot,hit in HITS.items():
        lines.extend(['    '+slot.lower()+'_descriptor:',
            '    dw 0x34,'+','.join(map(str,hit[1:])),abort])
    return '\n'.join([*lines,'}',''])

def callbacks():
    # Keep A05's ownership, takeover and interruption handling. The actual
    # enabled joint 29 now carries a custom track. No pointer substitution.
    src=(PARENT/'AchillesGrabs.asm').read_text(encoding='ascii')
    body=src[src.index('scope AchillesGrabs {'):src.index('    // a0=valid victim.')]
    body='// The authored path on native joint 29 carries the held opponent.\n'+body+'''    scope victim_physics_: {
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        jal pair_
        nop
        beqz v0,_end
        nop
        lw t0,0x95C(v0)
        beqz t0,_end
        nop
        lw t0,0x24(v1)
        sltiu t0,t0,Action.Thrown1
        beqz t0,_thrown
        nop
        jal 0x8014A6B4
        nop
        jal install_victim_
        lw a0,0x18(sp)
        b _end
        nop
        _thrown:
        jal 0x8014AB64
        nop
        _end:
        lw ra,0x14(sp)
        jr ra
        addiu sp,sp,0x20
    }
'''+src[src.index('    scope install_victim_'):]
    body=body.replace('active6..9','active4..7').replace('through the owned hand wrapper','from the authored track')
    body=body.replace('Attachment physics is finished and29','The final attachment is').replace('restored before','evaluated before')
    for slot,old in [('THROW_F','0x4208 //34'),('THROW_B','0x4210 //36')]:
        n=META[slot][0]
        half,low=struct.unpack('>HH',struct.pack('>f',n))
        assert not low and body.count(old)==1
        body=body.replace(old,f'0x{half:X} //{n}')
    return body

def install():
    assert inventory(PARENT)==read(PREVIOUS/'A05/build.json')['inputs']
    motion=read(OUT/'motion.json')
    (DEST/'recovery_data.asm').write_bytes(data().encode('ascii'))
    (DEST/'AchillesGrabs.asm').write_bytes(callbacks().encode('ascii'))
    routes=motion['routes']
    assert set(routes)==set(motion['clips'])=={p.stem for p in (DEST/'animations').glob('*.bin')}
    for s,(n,loop,marks) in META.items():
        clip=motion['clips'][s]
        assert clip['report']['duration_ticks']==n and clip['report']['loop']==loop and dict(clip['markers'])==marks
        routes[s].update(action_id=ROUTES[s],attachment='shield face, joint 29')
        if s=='GRAB_WAIT':routes[s].update(held_pose='GRAB_PULL terminal',reference_only=True)
        else:routes[s].update(commands=events(s),native_flags=0x10000001)
    save(DEST/'animation_sources.json',dict(schema='achilles-throws-a06',bindings=routes,
         authored_source_actions={r['action']:s for s,r in routes.items()}))
    (DEST/'README.md').write_bytes(b'''# Achilles A06
Keep achilles.blend with its profile, animation bindings and all exports.
The bronze actor uses vertex colours. Old textures remain for provenance.
The paired grab uses the hidden native attachment derived from the animated
shield. GRAB_WAIT shows the end of GRAB_PULL, held by the native wait state.
See scripts/achilles/throws and docs/achilles-throws.md for export and checks.
''')
    files={k:v for k,v in inventory(DEST).items() if k!='source-manifest.json'}
    changed={k for k in files if files[k]!=base['files'][k]}
    assert changed=={'animations/'+s+'.bin' for s in META}|{'README.md','achilles.blend','animation_sources.json',
            'recovery_data.asm','AchillesGrabs.asm'},changed
    base.update(schema='achilles-throws-a06',prior=digest(PARENT/'source-manifest.json'),files=files,
            animations=motion['clips'],authored=base['authored']+list(META),
            retargeted=[s for s in base['retargeted'] if s not in META],grab_actions=ROUTES,
            throw_descriptors=HITS,live_gameplay_verified=False)
    save(DEST/'source-manifest.json',base)
    print('Matched',len(files)+1,'files and',len(routes),'actions')
if __name__=='__main__':install()
