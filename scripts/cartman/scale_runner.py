"""One leased Cartman run. Compile in a private workspace without changing the shared build."""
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


def build(out):
    work=WORK/'workspace'
    dest=out/'candidate'
    dest.mkdir(exist_ok=True)
    rom=dest/f'CARTMAN-{out.name}-SRAM32.z64'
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
    for label,cmd in [('append',[sys.executable,'-u',str(work/'character_appender.py'),'--single_character',NAME]),
                      ('assemble',['cmd.exe','/d','/c',str(work/'patch_extra.bat')])]:
        print(label,flush=True)
        log=dest/(label+'.log')
        with log.open('wb') as f:
            result=subprocess.run(cmd,cwd=work,stdout=f,stderr=subprocess.STDOUT,
                                  env=dict(os.environ,PYTHONUTF8='1'),timeout=420)
        if result.returncode:
            print(log.read_text(errors='replace')[-1800:])
            raise RuntimeError(label)
    text=(work/'output.log').read_text(errors='replace')
    assert 'Not enough SRAM!' not in text and re.search(r'Added Character: Cartman',text,re.I)
    fighter=re.search(r'\bCartman ID: (0x[0-9a-f]+)',text,re.I)[1]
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



def install(out,full):
    write(PKG/'person.json',dict(scale=SCALE,build=1.,head=1.,waist=1.))
    package(PKG)
    cfg=yaml.safe_load((PKG/'config.yaml').read_text())
    cfg['results'].update(name='Cartman',name_x=30,name_scale=.85)
    attrs=cfg['attributes']
    attrs.update(weight=.91,run_speed=43.,dash_speed=48.,walk_speed_multi=.23,aerial_speed_max_x=28.,
                 push_range_width=148.,ecb_upper_y=465.,ecb_center_y=232.,ecb_width=142.,shadow_size=168.)
    attrs['hurtboxes']=[dict(bone=j,height=height,grabbable=grab,offset=offset,size=size)
       for j,height,grab,offset,size in [
        (2,1,True,[0,-35,0],[290,126,213]),(8,2,True,[0,20,0],[244,187,204]),
        (6,1,False,[0,0,0],[71,68,68]),(12,1,False,[0,0,0],[71,68,68]),
        (19,0,False,[0,0,0],[110,54,113]),(24,0,False,[0,0,0],[110,54,113])]]
    cfg['num_costumes']=1
    (PKG/'config.yaml').write_text(yaml.safe_dump(cfg,sort_keys=False),newline='\n')
    if full:
        import events,costumes,voice
        if not (PKG/'audio.json').exists(): voice.install()
        events.install()
        costumes.install(out)
    assert sha(PKG/'character.bin')==json.loads((out/'model.json').read_bytes())['character_sha256']
    write(PKG/'manifest.json',dict(library=sha(BASE/'motions.blend'),files={
        f.relative_to(PKG).as_posix():sha(f) for f in sorted(PKG.rglob('*'))
        if f.is_file() and f.name not in ('README.md','manifest.json') and not f.name.endswith('.blend1')}))


if __name__=='__main__':
    from source import prepare as extract
    from pathlib import Path
    ARCHIVE = Path(r'C:\Users\jack\.codex\codex-remote-attachments\01a2b992-6bec-7132-826f-6623a23328c5\94DFF079-6CE5-43B0-B070-E8C2420CB3D1\1-Nintendo-64-South-Park-Playable-Characters-Cartman.zip')
    assert os.getenv('BLITZ_HEAVY_LOCK_HELD')=='1'
    version,mode=sys.argv[1:3]
    assert mode in ('seed','author','export','compile','verify','preview')
    assert re.fullmatch('C[0-9]+[a-z]?',version)
    out=WORK/version
    out.mkdir(exist_ok=True,parents=True)
    if mode not in ('verify','preview') and (out/'candidate/build.json').exists():
        raise FileExistsError('Use a fresh version')
    if mode=='seed' and (PKG/'cartman.blend').exists():
        raise FileExistsError('The fitted scene already exists. Reopen with export or rebuild with author.')
    if mode in ('seed','author','export'):
        if mode in ('seed','author'):
            extract(Path(sys.argv[3]) if len(sys.argv)>3 else ARCHIVE)
        with (out/'blender.log').open('wb') as log:
            result=subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe',
                '--background','--factory-startup','--disable-autoexec','--threads','2','--python-exit-code','1',
                '-P',str(ROOT/'scripts/cartman/scene.py'),'--',version,mode],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=420)
        if result.returncode:
            print((out/'blender.log').read_text(errors='replace')[-1600:])
            result.check_returncode()
    if mode=='compile':
        # Rebuild the checked-in package directly. No Blender inputs are required.
        cfg=json.loads((PKG/'manifest.json').read_bytes())
        assert all(sha(PKG/k)==v for k,v in cfg['files'].items())
        build(out)
        sys.exit()
    if mode!='verify':
        from display import preview
        preview(out)
        if mode=='preview': sys.exit()
    if mode!='verify':
        install(out,'DSP_AIR' in json.loads((PKG/'animation_sources.json').read_bytes()))
        build(out)
    from verify import verify
    verify(out)
