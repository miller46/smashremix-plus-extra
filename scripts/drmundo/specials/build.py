"""Isolated Dr. Mundo special-move candidates. One heavy_resource.py job per invocation."""
import hashlib,json,os,re,shutil,subprocess,sys,time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
BASE=ROOT/'artifacts/boris-r43-dec22/workspace'
OUT=ROOT/'artifacts/drmundo/specials'
WORK=ROOT if '--installed' in sys.argv else OUT/'workspace'
PKG=WORK/'extra_characters/DrMundo'
SOURCE=BASE/'extra_characters/DrMundo'
HERE=Path(__file__).parent
BLENDER=Path('C:/Program Files/Blender Foundation/Blender 5.2/blender.exe')

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def inventory(p):
    return {f.relative_to(p).as_posix():digest(f) for f in sorted(p.rglob('*')) if f.is_file()}

def delay(path):
    assert digest(path/'src/InputDelay.asm')==digest(path/'smashremix/src/InputDelay.asm')==digest(ROOT/'src/InputDelay.asm')

def run(dest,name,command,wd):
    print(name,flush=True)
    with (dest/(name+'.log')).open('wb') as log:
        r=subprocess.run(command,cwd=wd,stdout=log,stderr=subprocess.STDOUT,timeout=500)
    if r.returncode:
        print((dest/(name+'.log')).read_text(errors='replace')[-1800:])
        r.check_returncode()

def seal():
    data=json.loads((OUT/'author.json').read_bytes())
    stage=data['stage']
    bind=json.loads((SOURCE/'animation_sources.json').read_bytes())
    moves=bind['gameplay']['custom_action_overrides']
    moves['Neutral B ground/air']='Infected Cleaver. Separate planted and airborne throws, release 14, end 46, 12-tick spin, independent empty grip.'
    if stage>=2:
        moves['Down B ground/air']='Burning Agony. Toggle on tick 7. Three orbiting fires, self damage, normal movement after tick 22.'
        bind['signature_identity_targets']['maximum_dosage_regeneration']='Replaced by Burning Agony. No healing.'
    if stage>=3:
        moves['Up B ground/air']='Code Purple. Chest thump, steerable launch on 7, shoulder hit 8 through 17, fall and heavy landing.'
    bind['gameplay']['mode']='60 owned clips and 159 calibrated resources. Manual match review pending.'
    (PKG/'animation_sources.json').write_text(json.dumps(bind,indent=2)+'\n',newline='\n')
    meta=json.loads((SOURCE/'source-manifest.json').read_bytes())
    meta.update(schema='drmundo-specials-v1',blend_sha256=digest(PKG/'drmundo.blend'),
        character_sha256=digest(PKG/'character.bin'),model_bytes=(PKG/'character.bin').stat().st_size,
        custom_regeneration_implemented=stage<2,grab_runtime_identity=dict(path='DrMundoGrabs.asm',artifact_sha256=digest(PKG/'DrMundoGrabs.asm')))
    meta['specials']=dict(stage=stage,hand=data['hand'],actions=data['slots'],blade=data['blade'],
        provenance='Current bindings and file hashes supersede the R43 historical authoring and geometry reports.',
        base_manifest=digest(SOURCE/'source-manifest.json'))
    for s,row in data['slots'].items():
        meta['animations'][s]=dict(action=bind['bindings'][s]['action'],sha256=digest(PKG/'animations'/(s+'.bin')),**row)
    meta['files']={k:v for k,v in inventory(PKG).items() if k!='source-manifest.json'}
    (PKG/'source-manifest.json').write_text(json.dumps(meta,indent=2)+'\n',newline='\n')

def build(dest,installed=False):
    delay(WORK)
    if not installed:
        seal()
    before=inventory(PKG)
    dest.mkdir(parents=True,exist_ok=False)
    if installed:
        meta=json.loads((PKG/'source-manifest.json').read_bytes())
        assert meta['files']=={k:v for k,v in before.items() if k!='source-manifest.json'},'Unmatched fighter package'
        if '--skip-export' not in sys.argv:
            verify_scene(dest)
    start=time.time()
    run(dest,'append',[sys.executable,'-B','-u','character_appender.py','--single_character','DrMundo'],WORK)
    run(dest,'assemble',[os.environ['COMSPEC'],'/d','/c','call patch_extra.bat'],WORK)
    rom=WORK/'ssb64asm_extra.z64'
    assert rom.stat().st_mtime>=start and rom.read_bytes()[:4]==bytes.fromhex('80371240')
    text=(WORK/'output.log').read_text(errors='replace')
    assert 'Added Character: DRMUNDO' in text
    fighter=re.search(r'^DRMUNDO ID: (0x[0-9A-Fa-f]+)',text,re.M)[1]
    assert before==inventory(PKG)
    delay(WORK)
    for src,target in [(rom,rom.name),(WORK/'logfile.log','symbols.log'),(WORK/'output.log','output.log'),(WORK/'src/File.asm','File.asm')]:
        shutil.copy2(src,dest/target)
    report=dict(id=fighter,sha256=digest(rom),inputs=before,manual_playtest=False)
    (dest/'build.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Dr. Mundo',fighter,dest/rom.name,report['sha256'])

def verify_scene(dest):
    run(dest,'reexport',[str(BLENDER),'--background','--threads','2','--factory-startup',
        str(PKG/'drmundo.blend'),'--python-exit-code','1','--python',str(HERE/'verify_saved.py')],ROOT)

if __name__=='__main__':
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    arg=sys.argv[1]
    if arg=='--installed':
        dest=OUT/time.strftime('rebuild-%Y%m%d-%H%M%S')
        build(dest,True)
        subprocess.run([sys.executable,'-B','-u',str(HERE/'check.py'),dest.name,'--installed'],cwd=ROOT,check=True)
    elif arg=='verify':
        verify_scene(OUT/sys.argv[2])
    elif arg=='stage':
        from scripts.build_bomberman_motion29 import stage_workspace
        OUT.mkdir(parents=True,exist_ok=True)
        delay(BASE)
        stage_workspace(BASE,WORK,BASE/'extra_characters/Bomberman')
        assert inventory(SOURCE)==inventory(PKG)==inventory(ROOT/'extra_characters/DrMundo')
        print('Isolated R43',len(inventory(PKG)))
    elif arg=='author':
        run(OUT,'author',[str(BLENDER),'--background','--threads','2','--factory-startup',str(SOURCE/'drmundo.blend'),'--python-exit-code','1','--python',str(HERE/'author.py'),'--',sys.argv[2]],ROOT)
    else:
        build(OUT/arg)
