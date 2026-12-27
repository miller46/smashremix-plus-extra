"""Assemble and qualify a private single-character build using the locked checkout."""
import os
import re
import sys
import shutil
import time
import subprocess
import json
import yaml
from source import ROOT, PKG, WORK, BASE, NAME, write, sha
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human')]
from scripts.base_human.build import prepare, package
from preview import main as preview, SCALE


def install(out):
    preview(out)
    if not (PKG/'main.asm').exists():
        write(PKG/'person.json',dict(head=1.23,scale=SCALE,build=1.07,waist=.86))
        package(PKG)
        cfg=yaml.safe_load((PKG/'config.yaml').read_text())
        cfg['results'].update(name='Earthworm Jim',name_scale=.62,name_x=18)
        cfg['attributes'].update(weight=1.02,run_speed=54.,dash_speed=55.,walk_speed_multi=.31)
        cfg['attributes']['hurtboxes'][2].update(offset=[0,117,14],size=[103,102,104])
        for k in ('death_fgm','death_fgm_2','star_ko_fgm','damaged_fgm','attack_sfx_1','attack_sfx_2','attack_sfx_3','heavy_lift_fgm'):
            cfg['attributes'][k]='02B7'
        (PKG/'config.yaml').write_text(yaml.safe_dump(cfg,sort_keys=False))
    assert sha(PKG/'character.bin')==json.loads((out/'model.json').read_bytes())['character_sha256']
    bindings=json.loads((PKG/'animation_sources.json').read_bytes())
    assert {p.stem:sha(p) for p in (PKG/'animations').glob('*.bin')}=={k:v['sha256'] for k,v in bindings.items()}
    for slot,b in bindings.items():
        assert sha(out/(b['action']+'.bin'))==b['sha256']
    write(PKG/'manifest.json',dict(library=sha(BASE/'motions.blend'),files={
        f.relative_to(PKG).as_posix():sha(f) for f in sorted(PKG.rglob('*'))
        if f.is_file() and f.name not in ('README.md','manifest.json','.gitattributes')}))


def build(out):
    w=WORK/'workspace'
    dest=out/'candidate'
    dest.mkdir(exist_ok=True)
    rom=dest/('JIM-'+out.name+'-SRAM32.z64')
    if rom.exists():
        raise FileExistsError(rom)
    if not w.exists():
        prepare(w)
    if not (w/'smashremix/build').exists():
        shutil.copytree(ROOT/'smashremix/build',w/'smashremix/build')
    for file in ('smashremix/main.asm','smashremix/roms/filename_overrides.txt'):
        shutil.copyfile(ROOT/file,w/file)
    delay=sha(ROOT/'smashremix/src/InputDelay.asm')
    assert sha(ROOT/'src/InputDelay.asm')==delay==sha(w/'smashremix/src/InputDelay.asm')
    snap=out/'package'
    if snap.exists():
        snap.rename(out/('prior-'+str(time.time_ns())))
    shutil.copytree(PKG,snap)
    target=w/'extra_characters'/NAME
    if target.exists():
        assert target.resolve().parent==w.resolve()/'extra_characters'
        target.rename(out/('previous-'+str(time.time_ns())))
    shutil.copytree(snap,target)
    start=time.time()
    for label,cmd in [('append',[sys.executable,'-u','character_appender.py','--single_character',NAME]),
                      ('assemble',['cmd.exe','/d','/c','patch_extra.bat'])]:
        print(label,flush=True)
        log=dest/(label+'.log')
        with log.open('wb') as f:
            result=subprocess.run(cmd,cwd=w,stdout=f,stderr=subprocess.STDOUT,
                env=dict(os.environ,PYTHONUTF8='1'),timeout=320)
        if result.returncode:
            print(log.read_text(errors='replace')[-1900:])
            raise RuntimeError(label)
    text=(w/'output.log').read_text(errors='replace')
    assert 'Not enough SRAM!' not in text and re.search('Added Character: '+NAME,text,re.I)
    fighter=re.search(r'\b'+NAME+r' ID: (0x[0-9a-f]+)',text,re.I)[1]
    assert sha(w/'src/InputDelay.asm')==delay
    for file in ('ssb64asm_extra.z64','logfile.log','output.log','build/sram-layout.json','src/File.asm'):
        p=w/file
        assert p.stat().st_mtime>=start-1
        shutil.copyfile(p,rom if file.endswith('.z64') else dest/p.name)
    for file in ('character.bin','main.bin'):
        shutil.copyfile(w/'build/extra_characters'/NAME/file,dest/file)
    assert sha(rom)==sha(w/'ssb64asm_extra.z64')
    info=dict(id=fighter,rom=rom.name,sha256=sha(rom),symbols=sha(dest/'logfile.log'),input_delay=delay,
              package=sha(snap/'manifest.json'),version=out.name)
    write(dest/'build.json',info)
    print(info,flush=True)


if __name__=='__main__':
    assert os.getenv('BLITZ_HEAVY_LOCK_HELD')=='1'
    assert re.fullmatch('J[0-9]+[a-z]?',sys.argv[1])
    out=WORK/sys.argv[1]
    install(out)
    build(out)
    from preview import publish
    publish(out)
    from scripts.jim.check import check
    check(out)
