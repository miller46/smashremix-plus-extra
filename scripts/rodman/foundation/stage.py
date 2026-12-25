"""Scoped foundation candidate. Invoke each subcommand under scripts/heavy_resource.py."""
from pathlib import Path
import json,os,re,shutil,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human')]
from build import prepare,sha,write
from scripts.blitz_humanoid.profile import read_donor,derive_profile

BASE=ROOT/'extra_characters/Rodman'
HOME=ROOT/'artifacts/rodman/foundation'
FROZEN=ROOT/'extra_characters/_RodmanFoundation/Rodman'
HERE=Path(__file__).resolve().parent

def run(out,name,cmd,cwd=ROOT):
    path=out/(name+'.log')
    with path.open('xb') as f:
        p=subprocess.run(cmd,cwd=cwd,stdout=f,stderr=subprocess.STDOUT,
            env=dict(os.environ,PYTHONUTF8='1'),timeout=450)
    if p.returncode:
        print(path.read_text(errors='replace')[-1850:])
        raise RuntimeError(name)

def author(out,frozen,rebound=False):
    out.mkdir(parents=True)
    pkg=out/'Rodman'
    if frozen or rebound:
        src=ROOT/'extra_characters/_RodmanRebound/Rodman' if frozen and rebound else FROZEN
        shutil.copytree(src,pkg)
        hashes=json.loads((src.parent/'package.json').read_bytes())
        assert {p.relative_to(pkg).as_posix():sha(p) for p in pkg.rglob('*') if p.is_file()}==hashes
        if rebound and not frozen:
            shutil.copyfile(HERE/'rebound.asm',pkg/'rebound.asm')
            asm=pkg/'RodmanBasketball.asm'
            old=asm.read_text()
            assert old.count('dw ball_main_,0x80167C04,')==2
            at=old.index('    dunk_projectile:')
            text=old[:at]+old[at:].replace('dw ball_main_,0x80167C04,','dw ball_main_,dunk_map_,',1)
            text=text.replace('    scope fire_: {','    include "./rebound.asm"\n    scope fire_: {')
            asm.write_text(text,newline='\n')
    else:
        shutil.copytree(BASE,pkg,ignore=shutil.ignore_patterns('rodman.blend','animations',
            'source-manifest.json','kit-source.json','visual-source.json','animation_sources.json','README.md'))
        extra=['// Phase 1: keep native movement, contact and turn callbacks.']
        for name,k in [('Walk1','WALK_SLOW'),('Walk2','WALK_MEDIUM'),('Walk3','WALK_FAST'),('Turn','TURN'),
                     ('Crouch','CROUCH'),('CrouchIdle','CROUCH_IDLE'),('CrouchEnd','CROUCH_END')]:
            extra.append(f'Character.edit_action_parameters(RODMAN,Action.{name},File.RODMAN_ANIM_{k},-1,0x1)')
        for i,k in [(0,'WAIT'),(4,'SELECTED')]:
            extra.append(f'Character.edit_menu_action_parameters(RODMAN,{i},File.RODMAN_ANIM_MENU_{k},RodmanBasketball.empty_moveset,0x1)')
        (pkg/'main.asm').write_text((BASE/'main.asm').read_text().rstrip()+'\n\n'+'\n'.join(extra)+'\n',newline='\n')
    resources,main,model=read_donor(ROOT/'smashremix/roms/original.z64')
    assert derive_profile(resources,main,model)==json.loads((pkg/'profile.json').read_bytes())
    (out/'main.bin').write_bytes(main)
    (out/'character.bin').write_bytes(model)
    blender=os.getenv('BLENDER_EXE','C:/Program Files/Blender Foundation/Blender 5.2/blender.exe')
    mode='verify' if frozen else 'author'
    run(out,mode,[blender,'-t','2','--background','--disable-autoexec','--python-exit-code','1',
                   '--python',str(HERE/'author.py'),'--',str(out),mode])
    print((out/(mode+'.log')).read_text(errors='replace')[-860:])

def snapshot(work,out):
    # Retain the processed files alongside their ROM for future offline audits.
    saved=out/'processed'
    saved.mkdir()
    for f in ('main.bin','character.bin','basketball.bin'):
        shutil.copyfile(work/'build/extra_characters/Rodman'/f,saved/f)
    shutil.copyfile(work/'src/Action.asm',out/'Action.asm')

def compile_rom(out):
    pkg=out/'Rodman'
    rom=out/('RODMAN-'+out.name+'-SRAM32.z64')
    if rom.exists():raise FileExistsError(rom)
    info=json.loads((pkg/'foundation.json').read_bytes())
    assert sha(pkg/'rodman.blend')==info['source_sha256']
    assert sha(pkg/'character.bin')==info['model_sha256']
    assert (pkg/'portrait.png').is_file() and (out/'motion.json').is_file(), 'Run review.py before building'
    for k,v in info['clips'].items():assert sha(pkg/'animations'/(k+'.bin'))==v['report']['sha256']
    write(out/'sources.json',{p.relative_to(pkg).as_posix():sha(p) for p in pkg.rglob('*') if p.is_file()})
    work=HOME/'workspace'
    if not work.exists():prepare(work)
    if not (work/'smashremix/build').exists():shutil.copytree(ROOT/'smashremix/build',work/'smashremix/build')
    for file in ('smashremix/main.asm','smashremix/roms/filename_overrides.txt'):
        shutil.copyfile(ROOT/file,work/file)
    canonical=sha(ROOT/'smashremix/src/InputDelay.asm')
    assert canonical==sha(ROOT/'src/InputDelay.asm')==sha(work/'smashremix/src/InputDelay.asm')
    target=work/'extra_characters/Rodman'
    if target.exists():target.rename(out/'previous-inputs')
    shutil.copytree(pkg,target)
    start=time.time()
    run(out,'append',[sys.executable,'-u','character_appender.py','--single_character','Rodman'],work)
    run(out,'assemble',['cmd.exe','/d','/c','patch_extra.bat'],work)
    log=(work/'output.log').read_text(errors='replace')
    assert re.search(r'Added Character: RODMAN\b',log,re.I) and 'Not enough SRAM!' not in log
    ident=re.search(r'\bRodman ID: (0x[0-9a-f]+)',log,re.I)[1]
    assert sha(work/'src/InputDelay.asm')==canonical
    for f in ('ssb64asm_extra.z64','logfile.log','output.log','src/File.asm','build/sram-layout.json'):
        src=work/f
        assert src.stat().st_mtime>=start-1
        shutil.copyfile(src,rom if f.endswith('.z64') else out/src.name)
    snapshot(work,out)
    write(out/'build.json',dict(rom=rom.name,rom_sha256=sha(rom),symbols_sha256=sha(out/'logfile.log'),
          id=ident,clips=len(info['clips']),input_delay=canonical))
    print(rom.name,ident,sha(rom))

if __name__=='__main__':
    op,v=sys.argv[1:]
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1' and re.fullmatch('P[0-9]+[a-z]?',v)
    out=HOME/v
    if op in ('author','verify','author-ball','verify-ball'):
        author(out,op.startswith('verify'),op.endswith('-ball'))
    elif op=='build':compile_rom(out)
    else:raise ValueError(op)
