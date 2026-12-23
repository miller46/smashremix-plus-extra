"""Install an A08 fighter-only menu and name call on the complete A07 package."""
from presentation import *
from stage import DEST,PARENT,OUT,PREVIOUS
from scripts.build_bomberman_motion29 import inventory,digest
import check,shutil,badges

read,write=check.read,check.write
ROWS={0:'IDLE',4:'SELECTED',5:'LOSS',13:'SELECTED',14:'SELECTED'}

def install():
    assert inventory(PARENT)==read(PREVIOUS/'A07/build.json')['inputs']
    base=read(PARENT/'source-manifest.json')
    motion=read(OUT/'motion.json')
    routes=motion['routes']
    assert set(routes)==set(motion['clips'])=={p.stem for p in (DEST/'animations').glob('*.bin')}
    for s,(n,loop,marks) in META.items():
        clip=motion['clips'][s]
        assert clip['report']['duration_ticks']==n and clip['report']['loop']==loop and dict(clip['markers'])==marks
    for s in set(ROWS.values()):
        routes[s]['menu_actions']=[i for i,k in ROWS.items() if k==s]
        routes[s]['menu_flags']=1
    write(DEST/'animation_sources.json',dict(schema='achilles-polish-a08',bindings=routes,
         authored_source_actions={r['action']:s for s,r in routes.items()}))
    text=(PARENT/'AchillesIdentity.asm').read_text().rstrip()+'\n'
    for i,s in ROWS.items():
        text+=f'Character.edit_menu_action_parameters(ACHILLES, {i}, File.ACHILLES_ANIM_{s}, AchillesIdentity.quiet, 1)\n'
    (DEST/'AchillesIdentity.asm').write_bytes(text.encode('ascii'))
    conf=(PARENT/'config.yaml').read_text().split('\n',1)[1]
    conf='# Achilles A08. Original winged-spear fighter.\n'+conf.rstrip()+'''
sounds: {7FF0: announcer}
announcer_fgm: 7FF0
sounds_special:
  7FF0: {sample_rate: 16000, fgm_type: VOICE, reverb: 0, length: -1, loop: false}
'''
    (DEST/'config.yaml').write_bytes(conf.encode('ascii'))
    call=read(OUT/'call.json')
    assert digest(OUT/'announcer.aifc')==call['sha256']
    (DEST/'sounds').mkdir(exist_ok=True)
    shutil.copyfile(OUT/'announcer.aifc',DEST/'sounds/announcer.aifc')
    (DEST/'README.md').write_bytes(b'''# Achilles A08
Keep the original A07 fighter, profile and bindings together with the A08
presentation and name call. See scripts/achilles/polish and docs/achilles-polish.md
for the Remix recording edits, menu routing, artwork and checks.
''')
    base.update(schema='achilles-polish-a08',prior=digest(PARENT/'source-manifest.json'),
            animations=motion['clips'],authored=list(dict.fromkeys(base['authored']+list(META))),
            retargeted=[s for s in base['retargeted'] if s not in META],announcer=call,
            menu=ROWS,live_gameplay_verified=False)
    check.info=base
    actor=check.collect(META,act)
    actor['frames']={k:m for k,m in actor['frames'].items() if k.startswith((*META,'IDLE'))}
    write(OUT/'actor.json',actor)
    art=badges.paint(actor)
    files={k:v for k,v in inventory(DEST).items() if k!='source-manifest.json'}
    changed={k for k in files.keys()|base['files'].keys() if files.get(k)!=base['files'].get(k)}
    assert changed=={'animations/'+s+'.bin' for s in META}|{'README.md','achilles.blend',
            'animation_sources.json','AchillesIdentity.asm','sounds/announcer.aifc','config.yaml',*art},changed
    base.update(files=files)
    write(DEST/'source-manifest.json',base)
    print(len(files)+1,'matched inputs',len(routes),'animations')
if __name__=='__main__':install()
