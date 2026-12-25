"""Join matched R44 and standalone packages without rebuilding the shared checkout."""
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from build_bomberman_motion29 import ROOT, digest, inventory, read, write

A = ROOT / 'artifacts'
BASE = A / 'throw-r44'
DEST = A / 'roster-r45'
W = DEST / 'workspace'
OUT = DEST / 'candidate'
ROM = 'ssb64asm_extra.z64'
RELEASE = 'EXTRA34-20261224R45-ROSTER-SRAM96.z64'
REVISIONS = {
    'Achilles': 'achilles/redesign/throw-fix/A10',
    'DrMundo': 'drmundo/embers/M09',
    'Scorpion': 'n56/Pair',
    'SubZero': 'n56/Pair',
    'Dragonite': 'dragonite/stadium/D7',
    'Kamek': 'kamek/K9',
}
PEOPLE = ('Core', 'Stout', 'Tall')
H04 = A / 'base-human/H04-input'

def sources():
    old = read(BASE/'candidate/build.json')
    q = read(BASE/'candidate/qualification.json')
    assert q['passed'] and q['rom'] == old['rom_sha256'] == digest(ROOT/'Playtest'/q['release'])
    packages = {n:(BASE/'workspace/extra_characters'/n, inputs) for n,inputs in old['inputs'].items()}
    assert len(packages)==29
    for n,key in REVISIONS.items():
        d = A/key
        record = read(d/'build.json')['inputs']
        # M09 reassembled from the M08b append. Its complete source lives here.
        root = ROOT if n=='DrMundo' else d.parent/'workspace'
        packages[n] = (root/'extra_characters'/n,record.get(n,record))
    for n in PEOPLE:
        d = H04/'fighters'/n
        sha = read(H04/'H04/build.json')['packages'][n]
        assert digest(d/'manifest.json')==sha
        packages[n]=(d,read(d/'manifest.json')['files']|{'manifest.json':sha})
    assert len(packages)==34
    return packages

def lease():
    if not __debug__ or os.environ.get('BLITZ_HEAVY_LOCK_HELD')!='1':
        raise RuntimeError('Run through scripts/heavy_resource.py with assertions enabled')

def stage():
    W.mkdir(parents=True)
    OUT.mkdir()
    source=BASE/'workspace'
    # Only immutable appender inputs are linked. All mutable build, generated
    # assembly, overrides, logs and ROM outputs are private regular files.
    for name in ('extra_graphics','extra_imports','extra_music','extra_resources','extra_stages',
                 'extra_toggles','templates','smashremix/assembler','smashremix/build','smashremix/src'):
        shutil.copytree(source/name,W/name,copy_function=os.link,ignore=shutil.ignore_patterns('.git','__pycache__'))
    for name in ('smashremix_extra','smashremix_overwrite'):
        shutil.copytree(source/name,W/name,ignore=shutil.ignore_patterns('.git','__pycache__'))
    for name in ('character_appender.py','SSB.py','patch_extra.bat','version.txt','ini.txt','rdb.txt','smashremix/main.asm'):
        shutil.copyfile(source/name,W/name)
    processor=Path('smashremix_extra/character/processor.py')
    before=(W/processor).read_bytes()
    # The separate releases use FILE_10 and up. Keep the corresponding
    # parser fix local even with a clean checkout of the older appender.
    after=before.replace(rb'FILE_(\d)}',rb'FILE_(\d+)}')
    assert after.count(rb'FILE_(\d+)}')==1
    (W/processor).write_bytes(after)
    (W/'smashremix/roms').mkdir()
    for name in ('filename_overrides.txt','original.z64','ssb.rom'):
        rel=Path('smashremix/roms')/name
        os.link(source/rel,W/rel)
    inputs={}
    for n,(d,expected) in sources().items():
        full=inventory(d)
        expected={k.replace('\\','/'):v for k,v in expected.items()}
        assert full==expected,(n,sorted(k for k in full.keys()|expected.keys() if full.get(k)!=expected.get(k))[:10])
        inputs[n]=full
        target=W/'extra_characters'/n
        # Keep large authoring records in their original packages. They are
        # pinned above, and no runtime file comes from a different version.
        for name in full:
            if name.lower().endswith(('.json','.blend','.blend1','.fbx','.dae','.obj','.smd')):continue
            f=target/name
            f.parent.mkdir(parents=True,exist_ok=True)
            if n=='DrMundo':shutil.copyfile(d/name,f)
            else:os.link(d/name,f)
        print(n,len(full),flush=True)
    write(OUT/'sources.json',inputs)

def delay():
    assert len({digest(f) for f in (ROOT/'src/InputDelay.asm',ROOT/'smashremix/src/InputDelay.asm',
            W/'smashremix/src/InputDelay.asm', W/'src/InputDelay.asm') if f.exists()})==1

def run(name,cmd):
    logfile=OUT/(name+'.log')
    print(time.ctime(), name,shutil.disk_usage(W).free,flush=True)
    if logfile.exists():
        logfile.rename(OUT/(name+'-'+str(time.time_ns())+'.log'))
    with logfile.open('xb') as stream:
        r=subprocess.run(cmd,cwd=W,stdout=stream,stderr=subprocess.STDOUT,timeout=1500)
    if r.returncode:
        print(logfile.read_text(errors='replace')[-1300:])
        r.check_returncode()

def preview_source():
    """Give the second Sonic model a CSS-only request list, just like the first."""
    p=W/'character_appender.py'
    source=p.read_text(encoding='utf8')
    marker='        injector.save(on_progress=print)'
    assert source.count(marker)==1
    patch=r'''        # Keep both forms and all model references. The nested Main's
        # original request list loads entry, shield, spring and motion files
        # into every preview cache budget, even though CSS only needs models.
        import struct
        nested=injector.entries[0xe38]
        assert len(nested.idx)==222 and nested.idx.count(b'\x0e\x39')==96
        preview=len(injector.entries)
        injector.entries.append(nested.data, b'\x0e\x39'*111, nested.tbl, nested.res)
        req=Path('src/req/SONIC_MODEL.req')
        raw=req.read_bytes()
        assert raw==b'\x0d\xa9\x0e\x38'+b'\x0d\xa9'*109
        req.write_bytes(raw[:2]+struct.pack('>H',preview)+raw[4:])
        # Recompute the size through measure_preview_plan with the new
        # graph. Remove only the legacy full-graph floor for this preview.
        css=Path('src/CharacterSelect.asm')
        text=css.read_bytes()
        floor=b'0x16320 + 0x22260 + 0x170E8 + 0x200'
        assert text.count(floor)==1
        css.write_bytes(text.replace(floor,b'0x2e5d0'))

'''
    p.write_text(source.replace(marker,patch+marker),encoding='utf8')

def portrait_source():
    # All 28 unique portraits fit alongside a single shared white tile.
    # Stock portraits and both bookends retain their own adjacent flashes.
    p=W/'smashremix_extra/character/processor.py'
    text=p.read_text(encoding='utf8')
    cut=text.index('                # Check for flash portrait')
    end=text.index('        self.add_to_css_strings.append(',cut)
    text=text[:cut]+'''                assert w == h == 32
                if len(self.character_portrait_defs) == 28:
                    tile = append_image("scripts/0A05.bin", "scripts/0A05.bin",
                                        [(255,255,255,255)]*1024,32,32,ImageMode.RGBA5551)
                    assert tile+16 == 0x3FD40

'''+text[end:]
    p.write_text(text,encoding='utf8')

def portrait_flash():
    f=W/'src/CharacterSelect.asm'
    text=f.read_bytes()
    assert text.count(b'portrait_offsets.MARIO, BOOKEND_BONUS_PORTRAIT)')==1
    assert (W/'scripts/0A05.bin').stat().st_size==261512
    marker=b'    macro set_white_flash_texture()'
    hook=b'''    // t2 is the offset, a1 points at the adjacent flash on entry.
    scope roster_flash_: {
        li      t3, 0x312C0
        sltu    t3, t2, t3
        bnez    t3, _draw
        nop
        subu    a1, a1, t2
        li      t3, 0x3F4E0
        addu    a1, a1, t3
        _draw:
        j       0x800CCFDC
        nop
    }

'''
    assert text.count(marker)==1
    text=text.replace(marker,hook+marker)
    i=text.index(b'jal     0x800CCFDC',text.index(marker))
    assert b'addiu   a1, a1, 0x0860' in text[i:i+70]
    f.write_bytes(text[:i]+text[i:].replace(b'jal     0x800CCFDC',b'jal     roster_flash_',1))

def append():
    delay()
    run('append',[sys.executable,'-B','-u','character_appender.py','--sram-profile','banked96'])
    delay()
    layout=read(W/'build/sram-layout.json')
    assert layout['profile']=='banked96'
    assert layout['identity_subject']['fighter_slots']==131
    assert set(layout['identity_subject']['ordered_extra_roster'])==set(read(OUT/'sources.json'))
    write(OUT/'sram-layout.json',layout)

def remap():
    # The two Knuckles packages originally embed IDs from a different
    # roster. Their paired variants supply the same events with named SFX.
    text=(OUT/'append.log').read_text(errors='replace')
    errors=re.findall(r'Invalid SFX ID 0x(....) in extra_characters/(\w+)//moveset/(\w+.bin)',text)
    assert len(errors)==26 and {n for _,n,_ in errors}=={'Knuckles','CBKnuckles'}
    changes=[]
    for value,n,fn in errors:
        peer=n.replace('Knuckles','MKnuckles')
        file=Path('extra_characters')/n/'moveset'/fn
        other=Path('extra_characters')/peer/'moveset'/fn
        raw=(W/file).read_bytes()
        assert raw==(W/other).read_bytes()
        path=W/'build'/file
        donor=(W/'build'/other).read_bytes()
        i,=[i for i in range(0,len(raw),4) if raw[i:i+2] in (b'\x44\0',b'\x48\0') and raw[i+2:i+4]==bytes.fromhex(value)]
        assert donor[:i+2]==raw[:i+2] and donor[i+4:]==raw[i+4:]
        assert donor!=raw and path.read_bytes() in (raw,donor)
        assert not path.samefile(W/file)
        path.write_bytes(donor)
        changes.append(dict(fighter=n,file=fn,offset=i+2,old=value,new=donor[i+2:i+4].hex()))
    write(OUT/'sfx.json',changes)

def unsigned_slots():
    # NBANJO, NPEACH and NCRASH now cross 0x7F. Keep the old signed
    # sentinel tests on non-ID fields intact.
    changes={}
    for name,pattern in [('BGM','get character id'),('TagTeam','char_id|variant with same model'),
                         ('Training','char id'),('CharacterSelect','character ID entry in table')]:
        f=W/'src'/(name+'.asm')
        data=f.read_bytes()
        updated,count=re.subn(rb'(?im)^([ \t]*)lb(?=[ \t]+[^\r\n]*//[^\r\n]*(?:'+pattern.encode()+rb'))',rb'\1lbu',data)
        if count:f.write_bytes(updated)
        changes[name]=count
    print('Unsigned slots',changes,flush=True)
    assert changes['BGM']==1 and changes['TagTeam']>=5 and changes['Training']==12
    write(OUT/'unsigned.json',changes)

def assemble():
    delay()
    start=time.time()
    run('assemble',[os.environ['COMSPEC'],'/d','/c','call patch_extra.bat'])
    assert (W/ROM).stat().st_mtime>=start
    output=(W/'output.log').read_text(errors='replace')
    assert 'Not enough SRAM!' not in output
    ids=dict(re.findall(r'^([A-Z0-9_]+) ID: (0x[0-9A-Fa-f]+)',output,re.M))
    sources_record=read(OUT/'sources.json')
    for n,record in sources_record.items():
        assert 'Added Character: '+n.upper() in output and n.upper() in ids,n
        packages=inventory(W/'extra_characters'/n)
        assert all(record[k]==v for k,v in packages.items())
    assert len({ids[n.upper()] for n in sources_record})==34
    for name,dest in [(ROM,ROM),('logfile.log','symbols.log'),('output.log','output.log'),('src/File.asm','File.asm')]:
        assert not (OUT/dest).exists()
        (W/name).rename(OUT/dest)
    delay()
    record=dict(rom=str(OUT/ROM),symbols=str(OUT/'symbols.log'),rom_sha256=digest(OUT/ROM),
                symbols_sha256=digest(OUT/'symbols.log'),packages=ids,
                inputs_sha256=digest(OUT/'sources.json'),file_definitions_sha256=digest(OUT/'File.asm'))
    write(OUT/'build.json',record)
    print(record['rom_sha256'],{n:ids[n.upper()] for n in sources_record},flush=True)

if __name__=='__main__':
    lease()
    for key in sys.argv[1:] or ('stage','portrait_source','preview_source','append','remap','portrait_flash','unsigned','assemble'):
        dict(stage=stage,portrait_source=portrait_source,preview_source=preview_source,portrait_flash=portrait_flash,append=append,remap=remap,unsigned=unsigned_slots,assemble=assemble)[key]()
