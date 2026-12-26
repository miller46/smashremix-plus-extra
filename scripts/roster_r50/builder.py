"""Build the unified roster from pinned fighter packages and the R49 runtime."""
from pathlib import Path
import hashlib, inspect, json, os, re, shutil, subprocess, sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent),str(HERE.parents[1])]
import build_roster_r45 as b
from build_roster_r45 import ROOT, A, ROM, read, write, digest, inventory, lease
OLD=A/'contact-r49/final'
BASE=OLD/'candidate'
DEST=b.DEST=A/'roster-r50'
W=b.W=DEST/'workspace'
OUT=b.OUT=DEST/'candidate'
RELEASE=b.RELEASE='EXTRA35-20261225R50-UNIFIED-SRAM96.z64'
revisions={'Rodman':'rodman/foundation/P10','Zangief':'zangief/cyclone/Z10b',
           'Blitz':'blitz/finish/B08','Mises':'mises/seminar/L7','Gyarados':'gyarados/stadium/G5'}
old_sources=b.sources

def sources():
    before=read(BASE/'sources.json')
    prior=read(BASE/'qualification.json')
    assert prior['passed'] and digest(BASE/ROM)==prior['rom']==digest(ROOT/'Playtest'/prior['release'])
    packages={}
    for name,(path,_) in old_sources().items():
        if (OLD/'matched'/name).exists(): path=OLD/'matched'/name
        packages[name]=(path,before[name])
    for name,release in revisions.items():
        f=A/release
        path=f/name
        if name=='Gyarados':
            path=ROOT/'extra_characters/Gyarados'
            record=read(f/'build.json')['inputs']
        elif name=='Blitz':
            record=inventory(path)
            assert all(read(f/'contact-checks.json')['checks'].values())
            assert digest(path/'blitz.blend')==read(f/'report.json')['source_blend_sha256']
        elif name=='Mises':
            record=read(f/'build.json')['files']
        else:
            record=read(f/'sources.json')
        packages[name]=(path,{k.replace('\\','/'):v for k,v in record.items()})
    assert len(packages)==35
    return packages


def adapt(module,key,changes):
    """Keep the upstream assembler and assertions, with explicit R50 expectations."""
    src=inspect.getsource(getattr(module,key))
    for pattern,replace in changes.items():
        assert src.count(pattern)==1,(key,pattern)
        src=src.replace(pattern,replace)
    exec(compile(src,module.__file__,'exec'),vars(module))


def configure():
    b.sources=sources
    adapt(b,'stage',{"if n=='DrMundo':":"if n in ('DrMundo','Gyarados','Rodman','Zangief','Mises','Blitz'):"})
    adapt(b,'append',{'==131':'==132'})
    adapt(b,'assemble',{'==34':'==35'})
    adapt(b,'portrait_flash',{"assert text.count(b'portrait_offsets.MARIO, BOOKEND_BONUS_PORTRAIT)')==1":"assert b'Character.id.GYARADOS' in text",
        '        li      t3, 0x312C0':'''        // Move the last two stock flashes to the shared white tile.
        li      t3, 0x2E090
        beq     t2, t3, _shared
        nop
        li      t3, 0x2F148
        beq     t2, t3, _shared
        nop
        li      t3, 0x2E8F0
        beq     t2, t3, _shared
        nop
        li      t3, 0x2F9A8
        beq     t2, t3, _shared
        nop
        li      t3, 0x312C0''',
        '        subu    a1, a1, t2':'        _shared:\n        subu    a1, a1, t2'})


def fresh(f,data):
    tmp=f.with_suffix('.r50-new')
    with tmp.open('xb') as out:out.write(data)
    os.replace(tmp,f)


def change(f,old,new):
    raw=f.read_text(encoding='utf8')
    assert raw.count(old)==1,(f,old)
    fresh(f,raw.replace(old,new).encode())


def prepare():
    b.stage()
    b.preview_source()
    b.portrait_source()
    # Reuse two existing, same-format bitmap blocks and preserve all
    # relocation links. The shared white flash is selected by the CSS hook.
    p=W/'smashremix_extra/character/processor.py'
    marker='        elif os.path.isfile(f"{output_path}/portrait.png"):'
    change(p,marker,'''        elif character_folder in ("Gyarados","Rodman"):
            from smashremix_extra.image_appender import rgba5551, interleave
            ref={"Gyarados":0x2e8f0,"Rodman":0x2f9a8}[character_folder]
            pixels,w,h=get_image_data(f"{output_path}/portrait.png")
            assert w==h==32
            bitmap=rgba5551(pixels)
            interleave(bitmap,h)
            p=Path("scripts/0A05.bin")
            buf=bytearray(p.read_bytes())
            assert struct.unpack_from(">HH",buf,ref-16)==(32,32)
            assert 4*struct.unpack_from(">H",buf,ref-6)[0]==ref-0x810
            buf[ref-0x810:ref-0x10]=bitmap
            p.write_bytes(buf)
            portrait_texture=hex(ref)
'''+marker)
    (W/'roster-r50.ready').write_text('35')


def install():
    b.remap()
    b.portrait_flash()
    b.unsigned_slots()
    # Replay the R46 stability changes against generated files. R50's
    # character IDs differ from R46, so use exact hunks instead of copying.
    pins=read(HERE/'pinned.json')
    for name in pins:
        f=W/name
        fresh(f,f.read_text(encoding='utf8').encode())
        assert digest(f)==pins[name][0],name
    subprocess.run(['git','apply','--whitespace=nowarn',
                    '--directory='+W.relative_to(ROOT).as_posix(),'-'],cwd=ROOT,check=True,
                   input=(HERE/'runtime.patch').read_text(encoding='utf8').encode())
    finish_install()


def finish_install():
    # git apply can write CRLF on Windows even when the input patch is LF.
    # Use the same canonical text bytes as the pre-patch check.
    for name,(_,expected) in read(HERE/'pinned.json').items():
        data=(W/name).read_text(encoding='utf8').encode()
        assert hashlib.sha256(data).hexdigest()==expected,name
    stable=HERE.parent/'stability_r46'
    shutil.copyfile(stable/'Memory.asm',W/'src/Stability.asm')
    change(W/'main.asm','include "src/Stages.asm"','include "src/Stages.asm"\ninclude "src/Stability.asm"')
    for rel in ['Bomberman/BombermanSprites.asm','SubZero/SubZeroSpecials.asm']:
        path=Path('build/extra_characters')/rel
        fresh(W/path,(OLD/'workspace'/path).read_bytes())
    # Both wrapping throws used to overwrite the same native jump. Dispatch
    # to the same posed hand for these two rigs and preserve everyone else.
    pkg=W/'build/extra_characters'
    for name in ('Blitz','Skellington'):
        assert 'constant HAND_STRUCT_OFFSET(0x928)' in (pkg/name/'model_data.asm').read_text()
    change(pkg/'Blitz/BlitzMeleeBindings.asm','include "./BlitzThrow.asm"','// Joint selection shared with Skellington in the full roster.')
    change(pkg/'Skellington/SkellingtonThrow.asm','        lli t4, Character.id.SKELLINGTON\n        bne t3, t4, _end\n        nop',
        '''        lli t4, Character.id.BLITZ
        beq t3, t4, _wrapping
        lli t4, Character.id.SKELLINGTON
        bne t3, t4, _end
        nop
        _wrapping:''')
    change(pkg/'Blitz/moves_data.asm','Moveset.WAIT(20)\n    dw 0x5C000002','Moveset.WAIT(20)\n    dw 0x5C000001')
    change(pkg/'Blitz/moves_data.asm','dw 0x34, 11, 135, 75, 0, 55, 0','dw 0x34, 11, 45, 75, 0, 55, 0')

    shields()


def shields():
    # The bass macro defines a label in its caller's scope.
    for name,file in [('Mises','main.asm'),('Blitz','main.asm'),('Rodman','hair.asm')]:
        asm=W/'build/extra_characters'/name/file
        line,=[s for s in asm.read_text().splitlines() if s.startswith('Character.set_costume_shield_colors(')]
        change(asm,line,'scope '+name+'Shield {\n'+line+'\n}')


if __name__=='__main__':
    lease()
    configure()
    for cmd in sys.argv[1:] or ('prepare','append','install','assemble'):
        {'prepare':prepare,'append':b.append,'install':install,'shields':shields,'assemble':b.assemble}[cmd]()
