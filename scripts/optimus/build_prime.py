"""One locked, isolated single-character build. Never use the shared output directory."""
from pathlib import Path
import sys,os,time,shutil,subprocess,re,json
import yaml
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human')]
from build import prepare,sha,write,package
from preview import OUT,review

def stage(out):
    path=out/'fighters/Optimus'
    review(out)
    write(path/'person.json',dict(head=1.34,scale=1.11,build=1.25,waist=1.26))
    package(path)
    cfg=yaml.safe_load((path/'config.yaml').read_text())
    cfg['results'].update(name='Optimus Prime',name_scale=.65)
    cfg['attributes'].update(weight=.80,dash_speed=51.,run_speed=49.,walk_speed_multi=.27,
        jump_height_multi=.94,base_jump_height=22.56)
    for k in ('death_fgm','death_fgm_2','star_ko_fgm','damaged_fgm','attack_sfx_1','attack_sfx_2','attack_sfx_3','heavy_lift_fgm'):
        cfg['attributes'][k]='02B7'
    provenance=OUT/'provenance.json'
    if not provenance.exists():provenance=ROOT/'extra_characters/Optimus/provenance.json'
    shutil.copyfile(provenance,path/'provenance.json')
    if (path/'animations/DRIVE.bin').exists():
        from install import install
        install(path,cfg)
    (path/'config.yaml').write_text(yaml.safe_dump(cfg,sort_keys=False))
    (path/'.gitattributes').write_text('*.bin binary\n*.blend binary\n*.wav binary\n*.png binary\n*.json text eol=lf\n*.asm text eol=lf\n*.yaml text eol=lf\n*.txt text eol=lf\n',newline='\n')
    for f in path.rglob('*'):
        if f.suffix in ('.asm','.yaml','.json','.txt'):
            f.write_text(f.read_text().rstrip()+'\n',newline='\n')
    write(path/'manifest.json',dict(files={f.relative_to(path).as_posix():sha(f) for f in sorted(path.rglob('*'))
        if f.is_file() and f.name!='manifest.json'}))

def build(out,src):
    assert os.getenv('BLITZ_HEAVY_LOCK_HELD')=='1'
    work=OUT/'workspace'
    if not work.exists():prepare(work)
    if not (work/'smashremix/build').exists():
        shutil.copytree(ROOT/'smashremix/build',work/'smashremix/build')
    for file in ('smashremix/main.asm','smashremix/roms/filename_overrides.txt'):
        shutil.copyfile(ROOT/file,work/file)
    delay=sha(ROOT/'smashremix/src/InputDelay.asm')
    assert delay==sha(ROOT/'src/InputDelay.asm')==sha(work/'smashremix/src/InputDelay.asm')
    dest=out/'candidate'
    dest.mkdir(parents=True,exist_ok=True)
    rom=dest/'ssb64asm_extra.z64'
    if rom.exists():raise FileExistsError(rom)
    target=work/'extra_characters/Optimus'
    if target.exists():
        prior=out/'previous-input'
        target.rename(prior.with_name(prior.name+str(time.time_ns())))
    for file,digest in json.loads((src/'manifest.json').read_bytes())['files'].items():
        assert sha(src/file)==digest,file
    shutil.copytree(src,target)
    start=time.time()
    for label,cmd in [('append',[sys.executable,'-u','character_appender.py','--single_character','Optimus']),
                      ('assemble',['cmd.exe','/d','/c','patch_extra.bat'])]:
        print(label,flush=True)
        log=dest/(label+'.log')
        with log.open('wb') as f:
            result=subprocess.run(cmd,cwd=work,stdout=f,stderr=subprocess.STDOUT,
                env=dict(os.environ,PYTHONUTF8='1'),timeout=300)
        if result.returncode:
            print(log.read_text(errors='replace')[-2000:])
            raise RuntimeError(label)
    text=(work/'output.log').read_text(errors='replace')
    assert 'Not enough SRAM!' not in text and re.search('Added Character: OPTIMUS',text,re.I)
    fighter=re.search(r'\bOPTIMUS ID: (0x[0-9a-f]+)',text,re.I)[1]
    assert sha(work/'src/InputDelay.asm')==delay
    for file in ('ssb64asm_extra.z64','logfile.log','output.log','build/sram-layout.json','src/File.asm'):
        p=work/file
        assert p.stat().st_mtime>=start-1
        shutil.copyfile(p,dest/('symbols.log' if file=='logfile.log' else p.name))
    assert sha(rom)==sha(work/rom.name)
    for file in ('character.bin','main.bin'):
        shutil.copyfile(work/'build/extra_characters/Optimus'/file,dest/file)
    write(dest/'build.json',dict(packages={'OPTIMUS':fighter},rom_sha256=sha(rom),symbols_sha256=sha(dest/'symbols.log'),
        input_delay=delay,manifest=sha(src/'manifest.json'),version=out.name))
    print(out.name,fighter,sha(rom),flush=True)

if __name__=='__main__':
    out=OUT/sys.argv[1]
    src=out/'fighters/Optimus'
    if 'installed' in sys.argv:src=ROOT/'extra_characters/Optimus'
    elif 'only' not in sys.argv:stage(out)
    build(out,src)
