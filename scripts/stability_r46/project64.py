"""Reproduce the R47 diagnosis or build R48 with both Project64 repairs."""
import os
import subprocess
import shutil
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from stability_r46 import build as base
from build_roster_r45 import ROOT, ROM, read, write, digest, lease

R46 = ROOT/'artifacts/stability-r46/candidate'
assert read(R46/'qualification.json')['rom']=='2626268af185b00a21731391bf387ffacb9cee8b18594f22545aa536dcbe290e'
R47 = ROOT/'artifacts/billboards-r47/candidate'
VERSION = sys.argv[1]
if VERSION not in ('R47','R48'):
    raise ValueError('Expected R47 or R48 and a build/check name')
FIXED = VERSION=='R48'
DEST = base.DEST = base.builder.DEST = ROOT/('artifacts/landing-r48' if FIXED else 'artifacts/billboards-r47')
W = base.W = base.builder.W = DEST/'workspace'
OUT = base.OUT = base.builder.OUT = DEST/'candidate'
base.builder.RELEASE='EXTRA34-20261224R48-LANDING-SRAM96.z64'
ASM=Path('extra_characters/Bomberman/BombermanSprites.asm')
SUB=Path('extra_characters/SubZero/SubZeroSpecials.asm')


def landing():
    # Keep N56's other move changes. Replace only map_ with the tracked fix.
    dest=W/'build'/SUB
    before=digest(dest)
    assert before=='dfb663d4a66f7d763e6f7dafb1ba5e1e556fc6ad5cd3c9d23482697f995e71b0'
    text=dest.read_text()
    def block(src):
        start=src.index('    scope map_:')
        return src[start:src.index('    scope depart_:',start)]
    changed=text.replace(block(text),block((ROOT/SUB).read_text()))
    fresh=dest.with_suffix('.private')
    fresh.write_bytes(changed.encode())
    assert digest(fresh)=='2c6c3cfd4f0893bcf910ff322cbcf4f3e482c5d0429c0d000353abfad3e6cd8d'
    os.replace(fresh,dest)
    assert dest.stat().st_nlink==1 and digest(R47.parent/'workspace/build'/SUB)==before
    write(OUT/'landing-source.json',dict(source=SUB.as_posix(),before=before,after=digest(dest)))


def build():
    base.stage()
    base.patch()
    # Assemble private copies from the matched snapshot,
    # leaving the original hard-linked packages and R46 untouched.
    dest=W/'build'/ASM
    before=digest(dest)
    assert before==digest(R46.parent/'workspace/build'/ASM)
    assert before=='d3ebc5ebff7a3c4c34e2dc4b9c21019c612b7a0d605d1a5c16eda123ce5e9db2'
    fresh=dest.with_suffix('.private')
    shutil.copyfile(ROOT/ASM,fresh)
    os.replace(fresh,dest)
    assert dest.stat().st_nlink==1 and before!=digest(dest)
    if FIXED:
        landing()
    base.build()
    assert digest(R46.parent/'workspace/build'/ASM)==before
    record=read(OUT/'build.json')
    write(OUT/'attachment.json',dict(source=ASM.as_posix(),before=before,after=digest(dest),
          rom=record['rom_sha256'],parent=read(R46/'build.json')['rom_sha256']))


def verify(key):
    receipt=read(OUT/'attachment.json')
    info=read(OUT/'build.json')
    assert info['rom_sha256']==receipt['rom']==digest(OUT/ROM)
    assert receipt['after']==digest(W/'build'/ASM)==digest(ROOT/ASM)
    if key=='landing':
        import slide_landing
        slide_landing.check(R46,R47,OUT)
        (OUT/'landing.ok').write_text(receipt['rom'])
    elif key=='sprites':
        cmd=[sys.executable,'-B','tests/test_bomberman_sprite_runtime.py',
             '--rom',OUT/ROM,'--symbols',OUT/'symbols.log','--out',OUT/'sprites.json']
        subprocess.run(cmd,cwd=ROOT,check=True)
        data=read(OUT/'sprites.json')
        assert data['passed'] and data['world_draw'] and data['rom_sha256']==receipt['rom']
        (OUT/'sprites.ok').write_text(receipt['rom'])
    elif key=='publish':
        assert FIXED, 'R47 reproduced a crash and cannot be released'
        assert read(OUT/'landing.json')['rom']==receipt['rom']
        assert read(OUT/'landing-source.json')['after']==digest(W/'build'/SUB)
        assert read(OUT/'sram-layout.json')==read(R46/'sram-layout.json')
        data=read(OUT/'sprites.json')
        assert data['passed'] and data['world_draw'] and data['rom_sha256']==receipt['rom']
        assert data['symbols_sha256']==info['symbols_sha256']
        assert data['fixture_sha256']==digest(ROOT/'tests/test_bomberman_sprite_runtime.py')
        # Keep the automated emulator run separate from player and N64 reports.
        live=read(DEST/'live/summary.json')
        assert live['rom_sha256']==receipt['rom'] and live['items']=='High'
        assert any('Sub-Zero' in row['ports'] and row['stage']=='Meta Crystal' for row in live['matches'])
        assert any('Bomberman' in row['ports'] for row in live['matches'])
        assert live['slide_landings']==sum(len(row['slide_to_idle']) for row in live['matches'])>0
        for row in live['matches']:
            assert row['completed'] and row['returned_to_character_select']
            assert len(row['ports'])==4 and not row['flat_red_samples']
            assert digest(DEST/'live'/(row['id']+'.states'))==row['action_log_sha256']
            for name in ('css.png','stage.jpg','result.png','return.png'):
                rel=row['id']+'/'+name
                assert digest(DEST/'live'/rel)==row['evidence'][rel]
        for name in ('rules.png','high.png','high2.png'):
            assert digest(DEST/'live'/name)==live['settings'][name]
        base.verify(key,version='R48',additional=['sprites','landing'],project64=live)
    else:
        # The native dispatch audit otherwise defaults to the old expansion address.
        if key=='dispatch':
            assert read(OUT/'boot.json')['rom_sha256']==receipt['rom']
        base.verify(key)


if __name__=='__main__':
    lease()
    key,=sys.argv[2:]
    if key=='build':
        build()
    else:
        verify(key)
