"""Scoped Mises builds. Run through scripts/heavy_resource.py using the locked Python."""
from pathlib import Path
import json,os,sys,shutil,subprocess,time,re,hashlib

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
HOME=ROOT/'artifacts/mises/seminar'
BASE=ROOT/'extra_characters/Mises'
WORK=HOME/'workspace'
sys.path[:0]=[str(HERE),str(ROOT),str(ROOT/'scripts/base_human')]
from scripts.blitz_humanoid.profile import read_donor,derive_profile
from build import prepare,sha,write

def run(dest,what,cmd,cwd=ROOT):
    log=dest/(what+'.log')
    with log.open('wb') as f:
        r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,cwd=cwd,timeout=360,env=dict(os.environ,PYTHONUTF8='1'))
    if r.returncode:print(log.read_text(errors='replace')[-2100:]);raise RuntimeError(what)

def inputs(p):
    return {q.relative_to(p).as_posix():sha(q) for q in sorted(p.rglob('*')) if q.is_file()}

def start():
    HOME.mkdir(exist_ok=True,parents=True)
    res,a,b=read_donor(ROOT/'smashremix/roms/original.z64')
    assert derive_profile(res,a,b)==json.loads((BASE/'profile.json').read_bytes())
    (HOME/'main.bin').write_bytes(a)
    (HOME/'character.bin').write_bytes(b)
    if not (HOME/'prior').exists():shutil.copytree(BASE,HOME/'prior')
    if not WORK.exists():prepare(WORK)
    if not (WORK/'smashremix/build').exists():shutil.copytree(ROOT/'smashremix/build',WORK/'smashremix/build')
    for file in ('smashremix/main.asm','smashremix/roms/filename_overrides.txt'):
        shutil.copyfile(ROOT/file,WORK/file)

def author(out,mode):
    out.mkdir(exist_ok=True)
    if not (out/'Mises').exists():shutil.copytree(HOME/'prior',out/'Mises')
    exe=os.getenv('BLENDER_EXE','C:/Program Files/Blender Foundation/Blender 5.2/blender.exe')
    run(out,mode,[exe,'--background','--threads','2','--disable-autoexec','--python-exit-code','1','--python',str(HERE/'author.py'),'--',str(out),mode])
    print((out/(mode+'.log')).read_text(errors='replace')[-510:])

def build(out):
    pkg=out/'Mises'
    version=out.name
    rom=out/('MISES-'+version+'-SRAM32.z64')
    assert not rom.exists()
    canonical=sha(ROOT/'smashremix/src/InputDelay.asm')
    assert canonical==sha(ROOT/'src/InputDelay.asm')==sha(WORK/'smashremix/src/InputDelay.asm')
    target=WORK/'extra_characters/Mises'
    if target.exists():
        target.rename(out/('previous-'+str(time.time_ns())))
    shutil.copytree(pkg,target)
    assert inputs(pkg)==inputs(target)
    start=time.time()
    run(out,'append',[sys.executable,'-B','-u','character_appender.py','--single_character','Mises'],WORK)
    run(out,'assemble',['cmd.exe','/d','/c','patch_extra.bat'],WORK)
    log=(WORK/'output.log').read_text(errors='replace')
    assert re.search(r'Added Character: MISES\b',log,re.I) and 'Not enough SRAM!' not in log
    ident=re.search(r'\bMISES ID: (0x[0-9a-f]+)',log,re.I)[1]
    assert sha(WORK/'src/InputDelay.asm')==canonical
    for f in ('ssb64asm_extra.z64','logfile.log','output.log','src/File.asm','build/sram-layout.json'):
        src=WORK/f
        assert src.stat().st_mtime>=start-1
        shutil.copyfile(src,rom if f.endswith('.z64') else out/src.name)
    shutil.copyfile(WORK/'src/Action.asm',out/'Action.asm')
    (out/'processed').mkdir(exist_ok=True)
    for f in ('main.bin','character.bin'):
        shutil.copyfile(WORK/'build/extra_characters/Mises'/f,out/'processed'/f)
    assert rom.read_bytes()[:4]==bytes.fromhex('80371240')
    write(out/'build.json',dict(rom=rom.name,sha256=sha(rom),id=ident,input_delay=canonical,files=inputs(pkg)))
    print(rom,ident,sha(rom))

if __name__=='__main__':
    mode,version=sys.argv[1:]
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1' and re.fullmatch('L[0-9]+[a-z]?',version)
    out=HOME/version
    if mode=='stage':start()
    elif mode=='build':build(out)
    else:author(out,mode)
