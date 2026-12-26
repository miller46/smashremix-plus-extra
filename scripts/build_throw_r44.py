"""Build the four GrabWait repairs from the immutable R43 source capture."""
import json
import os
from hashlib import sha256
from pathlib import Path
import re
import shutil
import sys
import time

from build_bomberman_motion29 import ROOT, digest, inventory, read, write, run, stage_workspace

BASE = ROOT / 'artifacts/boris-r43-dec22'
DEST = ROOT / 'artifacts/throw-r44'
WORK = DEST / 'workspace'
OUT = DEST / 'candidate'
SOURCE = BASE / 'workspace'
OLD = BASE / 'candidate'
R43 = '0197b2648efa8959c5292410a918f5c7a5dd870b7a58d64fe42fa687c9454a0e'
TARGETS = ('Achilles', 'DrMundo', 'Scorpion', 'SubZero')
RELEASE = 'EXTRA29-20261223R44-THROWS-SRAM96.z64'
ROM = 'ssb64asm_extra.z64'


def stage():
    assert digest(OLD / ROM) == digest(ROOT / 'Playtest' / read(OLD / 'qualification.json')['release']) == R43
    DEST.mkdir(exist_ok=True)
    stage_workspace(SOURCE, WORK, SOURCE / 'extra_characters/Bomberman')
    # R43's offline status loaders used the wrong slot as well. Run the
    # corrected fixtures against R43's exact animations and movesets.
    for test in ('achilles_recovery', 'drmundo_grabs_runtime', 'scorpion_grabs_runtime',
                 'subzero_grabs_runtime', 'scorpion_grabs', 'subzero_grabs', 'drmundo_grabs'):
        rel = Path('tests') / f'test_{test}.py'
        shutil.copyfile(ROOT / rel, WORK / rel)
    for helper in ('identity_layer.py', 'identity_package.py'):
        rel = Path('scripts/achilles') / helper
        shutil.copyfile(ROOT / rel, WORK / rel)
    for n in TARGETS:
        rel = Path('extra_characters') / n / (n + 'Grabs.asm')
        path = WORK / rel
        original = path.read_bytes()
        assert original == (SOURCE / rel).read_bytes()
        assert original.count(b'sw t0,0x9D8(a0)') == 1
        repaired = original.replace(b'sw t0,0x9D8(a0)', b'sw t0,0x9DC(a0)')
        assert b'li t0,wait_interrupt_\n        sw t0,0x9DC(a0)' in repaired.replace(b'\r\n', b'\n')
        path.write_bytes(repaired)
        print(n, digest(path), flush=True)


def mundo_manifest():
    """Update active pins only. Prior export receipts stay byte-for-byte historical."""
    rel = Path('extra_characters/DrMundo')
    manifest = read(SOURCE / rel / 'source-manifest.json')
    name = 'DrMundoGrabs.asm'
    def normalized(base):
        return sha256((base / rel / name).read_bytes().replace(b'\r\n', b'\n')).hexdigest()
    runtime = manifest['grab_runtime_identity']
    assert runtime['path'] == name
    assert runtime['artifact_sha256'] == manifest['generated_files'][name] == normalized(SOURCE)
    runtime['artifact_sha256'] = manifest['generated_files'][name] = normalized(WORK)
    return manifest


def sync_manifests():
    """Refresh the package records that pin the repaired grab sources."""
    record = read(OUT / 'build.json')
    checks = WORK / 'scripts/ninja_gait.py'
    before = (SOURCE / 'scripts/ninja_gait.py').read_bytes()
    updated = before
    revisions = {}
    for n, key in MANIFESTS.items():
        folder = WORK / 'extra_characters' / n
        original = SOURCE / 'extra_characters' / n
        manifest = read(original / key)
        asm = n + 'Grabs.asm'
        assert digest(folder / asm) == record['inputs'][n][asm]
        if n == 'DrMundo':
            manifest = mundo_manifest()
        else:
            assert manifest['gait']['hashes'][asm] == digest(original / asm)
            manifest['gait']['hashes'][asm] = digest(folder / asm)
        data = (json.dumps(manifest, indent=2, allow_nan=False) + '\n').encode()
        assert (folder / key).read_bytes() in ((original / key).read_bytes(), data)
        old, new = digest(original / key), sha256(data).hexdigest()
        if n != 'DrMundo':
            assert updated.count(old.encode()) == 1
            updated = updated.replace(old.encode(), new.encode())
        (folder / key).write_bytes(data)
        revisions[n] = dict(manifest=key, before=old, after=new)
    assert checks.read_bytes() in (before, updated)
    if checks.read_bytes() != updated:
        checks.write_bytes(updated)
    write(OUT / 'metadata.json', revisions)


MANIFESTS = {'Scorpion': 'source-manifest.json', 'SubZero': 'export-manifest.json',
             'DrMundo': 'source-manifest.json'}


def build():
    assert digest(WORK / 'src/InputDelay.asm') == digest(WORK / 'smashremix/src/InputDelay.asm') == digest(ROOT / 'src/InputDelay.asm')
    OUT.mkdir()
    roster = read(OLD / 'sram-layout.json')['identity_subject']['ordered_extra_roster']
    before = {n: inventory(WORK / 'extra_characters' / n) for n in roster}
    assert len(before) == 29
    start = time.time()
    run(WORK, OUT, 'append', [sys.executable, '-B', '-u', 'character_appender.py', '--sram-profile', 'banked96'])
    run(WORK, OUT, 'assemble', [os.environ['COMSPEC'], '/d', '/c', 'call patch_extra.bat'])
    assert (WORK / ROM).stat().st_mtime >= start
    for src, dest in [(ROM, ROM), ('logfile.log', 'symbols.log'), ('output.log', 'output.log'),
                      ('src/File.asm', 'File.asm'), ('build/sram-layout.json', 'sram-layout.json')]:
        shutil.copy2(WORK / src, OUT / dest)
    output = (OUT / 'output.log').read_text(errors='replace')
    ids = dict(re.findall(r'^([A-Z0-9_]+) ID: (0x[0-9A-Fa-f]+)', output, re.M))
    assert ids == read(OLD / 'build.json')['packages']
    for n in roster:
        assert 'Added Character: ' + n.upper() in output and n.upper() in ids, n
        assert before[n] == inventory(WORK / 'extra_characters' / n), n
    receipt = dict(rom=str(OUT / ROM), symbols=str(OUT / 'symbols.log'),
                   rom_sha256=digest(OUT / ROM), symbols_sha256=digest(OUT / 'symbols.log'),
                   inputs=before, packages=ids, file_definitions_sha256=digest(OUT / 'File.asm'))
    write(OUT / 'build.json', receipt)
    sync_manifests()
    print(receipt['rom_sha256'], [(n, ids[n.upper()]) for n in (*TARGETS, 'Skellington')])


if __name__ == '__main__':
    if not __debug__ or os.environ.get('BLITZ_HEAVY_LOCK_HELD') != '1':
        sys.exit('Use the heavy resource lease with assertions enabled')
    stage()
    build()
