"""One leased Hulk run. Compile in a private workspace without changing the shared build."""
import os
import re
import sys
import shutil
import time
import json
import subprocess
import yaml
from source import ROOT, BASE, PKG, SCALE, WORK, NAME, write, sha
from scripts.base_human.build import package, prepare


def install(out,mode):
    if mode=='seed':
        write(PKG/'person.json',dict(scale=SCALE,build=1.45,head=1.16,waist=1.42))
        package(PKG)
        cfg=yaml.safe_load((PKG/'config.yaml').read_text())
        cfg['results'].update(name='Hulk',name_x=42,name_scale=1.)
        attrs=cfg['attributes']
        attrs.update(weight=.78,run_speed=48.,dash_speed=52.,walk_speed_multi=.255,aerial_speed_max_x=27.)
        attrs['hurtboxes'][2].update(offset=[0,52,34],size=[106,115,108])
        for k in ('death_fgm','death_fgm_2','star_ko_fgm','damaged_fgm','attack_sfx_1','attack_sfx_2','attack_sfx_3','heavy_lift_fgm'):
            attrs[k]='02B7'
        (PKG/'config.yaml').write_text(yaml.safe_dump(cfg,sort_keys=False),newline='\n')
    if mode not in ('seed','compile','export','refit'):
        import events, voice, costumes
        if not (PKG/'audio.json').exists():
            voice.install()
        if not (PKG/'sounds/clap.aifc').exists():
            voice.impact()
        full='combat' in mode or mode=='clap'
        events.install(full)
        if full:
            costumes.install(out)
    assert sha(PKG/'character.bin')==json.loads((out/'model.json').read_bytes())['character_sha256']
    clips=json.loads((PKG/'animation_sources.json').read_bytes())
    assert {p.stem:sha(p) for p in (PKG/'animations').glob('*.bin')}=={k:v['sha256'] for k,v in clips.items()}
    write(PKG/'manifest.json',dict(library=sha(BASE/'motions.blend'),files={
        f.relative_to(PKG).as_posix():sha(f) for f in sorted(PKG.rglob('*'))
        if f.is_file() and f.name not in ('README.md','manifest.json') and not f.name.endswith('.blend1')}))


def build(out):
    work=WORK/'workspace'
    dest=out/'candidate'
    dest.mkdir(exist_ok=True)
    rom=dest/f'HULK-{out.name}-SRAM32.z64'
    if rom.exists():
        raise FileExistsError(rom)
    if not work.exists():
        prepare(work)
    if not (work/'smashremix/build').exists():
        shutil.copytree(ROOT/'smashremix/build',work/'smashremix/build')
    for file in ('smashremix/main.asm','smashremix/roms/filename_overrides.txt'):
        shutil.copyfile(ROOT/file,work/file)
    delay=sha(ROOT/'smashremix/src/InputDelay.asm')
    assert sha(ROOT/'src/InputDelay.asm')==delay==sha(work/'smashremix/src/InputDelay.asm')
    target=work/'extra_characters'/NAME
    for p in [out/'package',target]:
        if p.exists():
            assert p.resolve().is_relative_to(WORK.resolve())
            p.rename(out/('previous-'+str(time.time_ns())))
        shutil.copytree(PKG,p)
    assert list(target.parent.iterdir())==[target]
    start=time.time()
    for label,cmd in [('append',[sys.executable,'-u','character_appender.py','--single_character',NAME]),
                      ('assemble',['cmd.exe','/d','/c','patch_extra.bat'])]:
        print(label,flush=True)
        log=dest/(label+'.log')
        with log.open('wb') as f:
            result=subprocess.run(cmd,cwd=work,stdout=f,stderr=subprocess.STDOUT,
                                  env=dict(os.environ,PYTHONUTF8='1'),timeout=420)
        if result.returncode:
            print(log.read_text(errors='replace')[-1800:])
            raise RuntimeError(label)
    text=(work/'output.log').read_text(errors='replace')
    assert 'Not enough SRAM!' not in text and re.search(r'Added Character: Hulk',text,re.I)
    fighter=re.search(r'\bHulk ID: (0x[0-9a-f]+)',text,re.I)[1]
    assert sha(work/'src/InputDelay.asm')==delay
    for file in ('ssb64asm_extra.z64','logfile.log','output.log','build/sram-layout.json','src/File.asm'):
        p=work/file
        assert p.stat().st_mtime>=start-1
        shutil.copyfile(p,rom if file.endswith('.z64') else dest/p.name)
    assert sha(rom)==sha(work/'ssb64asm_extra.z64')
    info=dict(id=fighter,rom=rom.name,sha256=sha(rom),symbols=sha(dest/'logfile.log'),input_delay=delay,
              package=sha(out/'package/manifest.json'),version=out.name)
    write(dest/'build.json',info)
    print(info,flush=True)


if __name__=='__main__':
    assert os.getenv('BLITZ_HEAVY_LOCK_HELD')=='1'
    version,mode=sys.argv[1:3]
    assert mode in ('seed','special','combat','replaycombat','refit','refitcombat','compile','export','verify','preview','clap')
    assert all(flag in ('--battle','--throws','--preview') for flag in sys.argv[3:])
    assert re.fullmatch('H[0-9]+[a-z]?',version)
    out=WORK/version
    out.mkdir(exist_ok=True,parents=True)
    if mode!='verify' and (out/'candidate/build.json').exists():
        raise FileExistsError('Use a new version to preserve the existing candidate')
    if mode=='seed' and (PKG/'hulk.blend').exists():
        raise FileExistsError('The Hulk scene already exists. Use export to reopen it.')
    if mode not in ('compile','verify','preview'):
        if mode=='seed':
            from source import prepare as source_files
            source_files()
        with (out/'blender.log').open('wb') as log:
            result=subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe',
                '--background','--factory-startup','--disable-autoexec','--threads','2','--python-exit-code','1',
                '-P','scripts/hulk/scene.py','--',version,mode],stdout=log,stderr=subprocess.STDOUT,timeout=420)
        if result.returncode:
            print((out/'blender.log').read_text(errors='replace')[-2000:])
            result.check_returncode()
    if mode not in ('verify','compile'):
        from display import preview
        preview(out)
        if mode=='preview' or '--preview' in sys.argv:
            sys.exit()
    if mode!='verify':
        install(out,mode)
        build(out)
    from verify import verify
    verify(out)
    for flag in sys.argv[3:]:
        subprocess.run([sys.executable,'-B','-u',str(ROOT/'scripts/hulk/battle.py'),version,flag],
                       check=True,timeout=850)
    if set(sys.argv[3:])=={'--throws','--battle'}:
        from receipt import review
        review(out)
    # A coordinator may queue the next reviewed group while this run assembles.
    # Inherit this lease, never wrap the child in a second heavy_resource.py.
    plan=out/'next.json'
    if plan.exists():
        next_version,next_mode,*options=json.loads(plan.read_bytes())
        assert options in ([],['--battle'])
        assert next_mode in ('special','combat','refitcombat','export')
        assert re.fullmatch('H[0-9]+[a-z]?',next_version) and not (WORK/next_version).exists()
        print('Next group',next_version,next_mode,flush=True)
        subprocess.run([sys.executable,'-B','-u',__file__,next_version,next_mode,*options],check=True,timeout=1700)
