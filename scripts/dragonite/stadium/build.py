"""Scoped, fresh Dragonite output with locked tools. Run under heavy_resource.py."""
from body import *
import shutil,re,subprocess,time
lease()
work=OUT/'workspace'
stage=work/'extra_characters/Dragonite'
def prepare():
    work.mkdir(exist_ok=True,parents=True)
    for name in ('SSB.py','character_appender.py','patch_extra.bat','version.txt','rdb.txt','ini.txt','smashremix/main.asm'):
        (work/name).parent.mkdir(exist_ok=True)
        shutil.copy2(ROOT/name,work/name)
    for name in ('extra_graphics','extra_imports','extra_music','extra_resources','extra_stages','extra_toggles',
                 'smashremix_extra','smashremix_overwrite','templates','smashremix/assembler','smashremix/src','smashremix/build'):
        shutil.copytree(ROOT/name,work/name,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','.git'))
    (work/'smashremix/roms').mkdir(exist_ok=True)
    for f in (ROOT/'smashremix/roms').iterdir():
        if f.is_file() and (f.name in ('original.z64','ssb64asm.z64') or f.suffix!='.z64'):
            shutil.copy2(f,work/'smashremix/roms'/f.name)
    (work/'extra_characters').mkdir(exist_ok=True)
    (work/'src').mkdir(exist_ok=True)
    shutil.copy2(ROOT/'src/InputDelay.asm',work/'src')
def inventory(p):
    return {str(f.relative_to(p)):sha(f) for f in p.rglob('*') if f.is_file()}
def delay():
    assert len({sha(path/'InputDelay.asm') for path in (ROOT/'src',work/'src',work/'smashremix/src',ROOT/'smashremix/src')})==1
def run(dest,name,cmd):
    with (dest/(name+'.log')).open('wb') as log:
        r=subprocess.run(cmd,cwd=work,stdout=log,stderr=subprocess.STDOUT,timeout=1000)
    if r.returncode:
        print((dest/(name+'.log')).read_text(errors='replace')[-1100:])
        r.check_returncode()
def build():
    delay()
    before=inventory(PKG)
    # The workspace is private. Preserve outputs of previous versions.
    dest=OUT/sys.argv[1]
    assert dest.parent==OUT and dest.name.startswith('D')
    dest.mkdir()
    if stage.exists():stage.rename(dest/'previous-input')
    shutil.copytree(PKG,stage)
    start=time.time()
    run(dest,'append',[sys.executable,'-B','-u','character_appender.py','--single_character','Dragonite'])
    run(dest,'assemble',[os.environ['COMSPEC'],'/d','/c','call patch_extra.bat'])
    rom=work/'ssb64asm_extra.z64'
    assert rom.stat().st_mtime>=start and rom.read_bytes()[:4]==bytes.fromhex('80371240')
    log=(work/'output.log').read_text(errors='replace')
    assert 'Added Character: DRAGONITE' in log
    fid=re.search(r'^DRAGONITE ID: (0x[0-9A-Fa-f]+)',log,re.M)[1]
    assert before==inventory(PKG)==inventory(stage)
    delay()
    target=dest/f'DRAGONITE-{dest.name}-SRAM32.z64'
    shutil.copy2(rom,target)
    assert sha(rom)==sha(target)
    for f in ['logfile.log','output.log','src/File.asm']:shutil.copy2(work/f,dest)
    write(dest/'build.json',dict(fighter_id=fid,sha256=sha(target),inputs=before,live_tested=False))
    print('Dragonite',fid,target,sha(target))
if sys.argv[1]=='prepare':prepare()
else:build()
