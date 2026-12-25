"""Reassemble the frozen R45 release with the stability fixes, in isolation."""
from pathlib import Path
import hashlib
import os
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import build_roster_r45 as builder
from build_roster_r45 import ROOT, ROM, digest, read, write, lease

OLD = builder.DEST
BASE = OLD/'candidate'
R45 = '5d2ad170becf5e8c2f021684cb9fc350b9359aa66e977e0e31d7ce897ff78e78'
DEST = builder.DEST = ROOT/'artifacts/stability-r46'
W = builder.W = DEST/'workspace'
OUT = builder.OUT = DEST/'candidate'
builder.RELEASE = 'EXTRA34-20261224R46-STABILITY-SRAM96.z64'


def stage():
    prev = read(BASE/'qualification.json')
    assert prev['passed'] and prev['rom']==R45==digest(BASE/ROM)==digest(ROOT/'Playtest'/prev['release'])
    W.mkdir(parents=True)
    OUT.mkdir()
    inputs = read(HERE/'inputs.json')

    def copy(source, dest):
        # Only immutable inputs are shared. The assembler's targets, including
        # the 'File.asm' it hands off to the verifier, are always fresh.
        if Path(dest).relative_to(W).as_posix() in inputs:
            shutil.copyfile(source,dest)
        else:
            os.link(source,dest)

    for name in ('src','build','extra_characters','smashremix','extra_graphics','extra_resources',
                 'extra_imports','extra_music','extra_stages','extra_toggles','scripts','templates'):
        shutil.copytree(OLD/'workspace'/name, W/name, copy_function=copy,
                        ignore=shutil.ignore_patterns('.git','__pycache__'))
    for name in ('main.asm','patch_extra.bat','version.txt','ini.txt','rdb.txt'):
        shutil.copyfile(OLD/'workspace'/name,W/name)
    for name in ('sources.json','sram-layout.json','sfx.json','unsigned.json'):
        shutil.copyfile(BASE/name,OUT/name)
    shutil.copyfile(BASE/'File.asm', W/'src/File.asm')
    builder.delay()


def patch():
    inputs = read(HERE/'inputs.json')

    def check(slot):
        for name, pair in inputs.items():
            path = W/name
            assert path.stat().st_nlink==1
            raw = path.read_text(encoding='utf8').encode()
            assert hashlib.sha256(raw).hexdigest()==pair[slot],name
            if slot==0:
                path.write_bytes(raw)

    # The patch uses exact, zero-context hunks between pinned before/after hashes.
    check(0)
    cmd=['git','apply','--unidiff-zero','--whitespace=nowarn',
         '--directory='+W.relative_to(ROOT).as_posix(),'-']
    # Windows checkouts may convert the patch to CRLF. Its targets above
    # are normalized to LF, so supply the same line endings to git.
    subprocess.run(cmd,cwd=ROOT,check=True,input=(HERE/'runtime.patch').read_text(encoding='utf8').encode())
    check(1)
    text = (W/'main.asm').read_text()
    anchor='include "src/Stages.asm"'
    assert text.count(anchor)==1
    shutil.copyfile(HERE/'Memory.asm',W/'src/Stability.asm')
    (W/'main.asm').write_text(text.replace(anchor,anchor+'\ninclude "src/Stability.asm"'))


def build():
    builder.assemble()
    record, old = [read(p/'build.json') for p in (OUT,BASE)]
    for key in ('packages','inputs_sha256','file_definitions_sha256'):
        assert old[key]==record[key],key
    assert digest(OUT/'sram-layout.json')==digest(BASE/'sram-layout.json')
    assert record['rom_sha256']!=R45
    write(OUT/'stability-inputs.json',dict(previous=R45, rom=record['rom_sha256'],
          changes={p:digest(HERE/p) for p in ('runtime.patch','Memory.asm','inputs.json')}))


def verify(key, version='R46', additional=(), project64=None):
    import verify_roster_r45 as checks
    checks.info=read(OUT/'build.json')
    checks.sha=checks.info['rom_sha256']
    checks.ids=checks.info['packages']
    assert digest(checks.R)==checks.sha and digest(checks.S)==checks.info['symbols_sha256']
    checks.L=checks.symbols(checks.S)
    assert checks.compiled_fighter_count(checks.L)==131
    if key=='publish':
        for gate in ('pressure','queues'):
            assert (OUT/(gate+'.ok')).read_text()==checks.sha
        record=read(OUT/'stability-inputs.json')
        assert record['rom']==checks.sha and record['previous']==R45
        for name,expected in record['changes'].items():
            assert digest(HERE/name)==expected,name
        assert read(DEST/'before.json')['sha256']==R45
        for p in (DEST/'after.json',DEST/'pressure.json',OUT/'queues.json'):
            assert read(p)['sha256']==checks.sha
        replay=read(DEST/'after.json')['cases']
        assert len(replay['projectiles'])==21
        assert replay['recycle']==dict(cycles=64,ports=4,objects=1)
        assert len(read(OUT/'queues.json')['data_screen'])==2
        assert read(OUT/'sram-layout.json')==read(BASE/'sram-layout.json')
        checks.publish(version=version,additional=['pressure','queues',*additional],project64=project64)
    elif key in ('pressure','queues'):
        import probe
        probe.DEST=DEST
        if key=='pressure':
            probe.run(BASE)
            probe.run(OUT)
        else:
            probe.queues(OUT)
        (OUT/(key+'.ok')).write_text(checks.sha)
    else:
        checks.run([key])


if __name__=='__main__':
    lease()
    command,=sys.argv[1:]
    if command=='build':
        stage()
        patch()
        build()
    else:
        verify(command)
