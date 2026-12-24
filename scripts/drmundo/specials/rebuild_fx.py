"""Incrementally assemble M09 from the private, successful M08b append.
No appender inputs changed except three verbatim ASM includes and metadata.
Only the fresh build/ copy and output logs under embers are writable targets.
"""
from build import *
from scripts.drmundo.movement.core import read,save
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
prior=ROOT/'artifacts/drmundo/grapple'
area=ROOT/'artifacts/drmundo/embers'
source=prior/'workspace'
dest=area/'M09'
work=area/'workspace'
name=Path('extra_characters/DrMundo')
asm=('DrMundoSpecials.asm','MundoFire.asm','burn_data.asm')
def assemble():
    delay(ROOT)
    delay(source)
    before=inventory(ROOT/name)
    special=(ROOT/name/'DrMundoSpecials.asm').read_text()
    callback=special.split('scope fire_:')[1].split('scope projectile_main_:')[0]
    assert re.findall(r'\b(?:sw|lw) ra, (0x\w+)\(sp\)',callback)==['0x14','0x14']
    previous=read(prior/'M08b/build.json')
    assert digest(source/'ssb64asm_extra.z64')==previous['sha256']
    assert inventory(source/name)==previous['inputs']
    assert read(ROOT/name/'source-manifest.json')['files']=={k:v for k,v in before.items() if k!='source-manifest.json'}
    assert before.keys()==previous['inputs'].keys()
    assert {k for k,v in before.items() if previous['inputs'][k]!=v}=={*asm,'source-manifest.json','animation_sources.json'}
    assert not (dest/'build.json').exists()
    work.mkdir(exist_ok=True)
    for k in ('src','smashremix','extra_imports','extra_toggles','extra_graphics','extra_resources','extra_stages','extra_music','smashremix_extra','smashremix_overwrite'):
        assert (work/k).resolve()==(source/k).resolve()
    for k in ('main.asm','patch_extra.bat'):shutil.copy2(source/k,work/k)
    assert (work/'build').resolve()==work/'build'
    if not (work/'build').exists():shutil.copytree(source/'build',work/'build')
    for k in asm:
        assert digest(source/'build'/name/k)==previous['inputs'][k]
        shutil.copy2(ROOT/name/k,work/'build'/name/k)
    for k in (source/'build'/name).rglob('*'):
        if k.is_file():
            rel=k.relative_to(source/'build')
            assert digest(work/'build'/rel)==(before[k.name] if k.name in asm else digest(k))
    start=time.time()
    run(dest,'assemble',[os.environ['COMSPEC'],'/d','/c','call patch_extra.bat'],work)
    rom=work/'ssb64asm_extra.z64'
    output=(work/'output.log').read_text(errors='replace')
    assert 'Added Character: DRMUNDO' in output
    fighter=re.search(r'^DRMUNDO ID: (0x[0-9A-Fa-f]+)',output,re.M)[1]
    assert rom.stat().st_mtime>=start and rom.read_bytes()[:4]==bytes.fromhex('80371240')
    assert before==inventory(ROOT/name)
    delay(work)
    for k,out in [('ssb64asm_extra.z64',rom.name),('logfile.log','symbols.log'),('output.log','output.log'),('src/File.asm','File.asm')]:
        shutil.copy2(work/k,dest/out)
    save(dest/'build.json',dict(id=fighter,sha256=digest(rom),inputs=before,manual_playtest=False,
        append_from=previous['sha256'],replaced_includes=asm))
    print(fighter,digest(rom))
if __name__=='__main__':
    assemble()
    subprocess.run([sys.executable,'-B','-u',str(HERE/'verify_fx.py')],cwd=ROOT,check=True,timeout=100)
    subprocess.run([sys.executable,'-B','-u',str(HERE/'replay_fx.py')],cwd=ROOT,check=True,timeout=100)
