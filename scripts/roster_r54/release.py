"""Assemble R53 and five standalone fighters in a clean private workspace."""
from pathlib import Path
import hashlib
import os
import subprocess
import sys
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE.parent/'recovery_r53')]
from scripts.recovery_r53.build import parent, roster, m, b, A, ROOT, ROM, read, write, digest
# Load the older fixtures before binding the shared builder to R54.
from scripts.clippy import checks as clippy

D = parent.D = b.DEST = m.DEST = A/os.environ.get('R54_FOLDER', 'roster-r54')
assert D.resolve().parent == A.resolve() and D.name.startswith('roster-r54')
W = parent.W = b.W = m.W = D/'workspace'
C = parent.C = b.OUT = m.OUT = D/'candidate'
E = parent.E = W/'extra_characters'
NAME = parent.NAME = b.RELEASE = m.RELEASE = 'EXTRA40-20261229R54-ROSTER-SRAM96.z64'
m.OLD = D/'overrides'
R53 = '6a4a7a34d419148d0773df236d97da9105d5fc32e3f06fcaac2731f5ec8173cc'
CARTRIDGE = '5a39411c48480ad6b9ac75fe819752717885899f97570c80afe3129b3823698f'
TREES = {
    'Cartman': '5abf837d755e255bab82d0fbfc653dfdb2a0c4b9',
    'Clippy': 'af4927d71fd76516e998bbb5319a0ee667e98bf9',
    'EarthwormJim': '8cd5b9750209eaf8ee28b5db8e6c96948f4e1daa',
    'Hulk': 'fa6037a7e43029a797ae89e2a0c0f77168cc1754',
    'Optimus': '7a056be995b9066c47272c4329642eb64601fd3a',
}
# Original portrait offsets. Only the white flash bitmaps after these are reused.
HOSTS = {'Cartman': 0x28cf0, 'EarthwormJim': 0x29da8, 'Hulk': 0x2ae68,
         'Optimus': 0x2bf20, 'Clippy': 0x2cfd8}


def overlay(old):
    # Recompute the three consecutive overlays. Verify the complete result
    # against R53 instead of requiring any previous local build workspace.
    from tune import changes
    files = {(n,k):data for n,k,data in roster.overlay(old)}
    def previous(n,k):
        return files[n,k] if (n,k) in files else old(n,k)
    updates = list(changes(previous))
    assert len(updates) == len({(n,k) for n,k,_ in updates})
    delta = {}
    for n,k,data in updates:
        assert data != previous(n,k)
        delta.setdefault(n,{})[k] = hashlib.sha256(data).hexdigest()
        files[n,k] = data
    write(C/'r53.json', delta)
    for (n,k),data in files.items():
        yield n,k,data


def add_fighters():
    assert digest(C/'sources.json') == R53
    inputs = read(C/'sources.json')
    changes = read(C/'changed.json')
    with parent.rebuild.blobs(ROOT,'HEAD') as blob:
        for name,tree in TREES.items():
            prefix = 'extra_characters/'+name
            assert subprocess.check_output(['git','rev-parse','HEAD:'+prefix],
                                           cwd=ROOT,text=True).strip() == tree
            paths = subprocess.check_output(['git','ls-tree','-r','--name-only','HEAD','--',prefix],
                                            cwd=ROOT,text=True).splitlines()
            for key in paths:
                path = W/key
                assert path.resolve().is_relative_to(E/name)
                path.parent.mkdir(parents=True,exist_ok=True)
                with path.open('xb') as stream:
                    stream.write(blob(key))
            assert name not in inputs
            inputs[name] = changes[name] = b.inventory(E/name)
            if name != 'Clippy':
                verify_manifest(name,inputs[name])
    assert len(inputs) == 40
    write(C/'sources.json',inputs)
    write(C/'changed.json',changes)


def verify_manifest(name,files):
    package = E/name
    for rel,sha in read(package/'manifest.json')['files'].items():
        if files[rel] == sha:
            continue
        # Jim's manifest uses the working-tree CRLF entries explicitly
        # listed in his .gitattributes. The staged Git blobs use LF.
        assert name == 'EarthwormJim'
        assert rel+' text eol=crlf' in (package/'.gitattributes').read_text().splitlines()
        raw = (package/rel).read_bytes().replace(b'\n',b'\r\n')
        assert hashlib.sha256(raw).hexdigest() == sha,rel


def portraits():
    path = W/'smashremix_extra/character/processor.py'
    marker = '        elif character_folder in ("Gyarados","Rodman"):'
    refs = {n:host+0x860 for n,host in HOSTS.items()}
    m.change(path,marker,f'        elif character_folder in {tuple(refs)!r}:\n'+
             f'            ref={refs!r}[character_folder]\n'+'''            if character_folder == "Clippy":
                art,w,h=get_image_data("extra_characters/Clippy/stock_icon_0.png")
                assert (w,h)==(8,10)
                pixels=[art[(y-1)//3*8+(x-4)//3] if 4<=x<28 and 1<=y<31 else (0,0,0,0)
                        for y in range(32) for x in range(32)]
            else:
                pixels,w,h=get_image_data(f"{output_path}/portrait.png")
                assert w==h==32
            from smashremix_extra.image_appender import rgba5551, interleave
            bitmap=rgba5551(pixels)
            interleave(bitmap,32)
            p=Path("scripts/0A05.bin")
            buf=bytearray(p.read_bytes())
            assert struct.unpack_from(">HH",buf,ref-16)==(32,32)
            assert 4*struct.unpack_from(">H",buf,ref-6)[0]==ref-0x810
            buf[ref-0x810:ref-0x10]=bitmap
            p.write_bytes(buf)
            portrait_texture=hex(ref)
'''+marker)


def stage():
    # A clean clone has no generated src/ yet. Check every existing copy
    # against the pinned submodule, including the newly staged input.
    b.delay()
    b.stage = parent.rebuild.stage
    m.prepare()
    b.delay()
    import moves
    roster.original = moves.changes
    with patch.object(moves,'changes',overlay):
        parent.export()
    add_fighters()
    portraits()


def configure():
    adapt = m.adapt
    def counts(module,key,changes):
        if module is b and key in ('append','assemble'):
            changes = {'==131':'==137'} if key == 'append' else {'==34':'==40'}
        return adapt(module,key,changes)
    with patch.object(m,'adapt',counts):
        m.configure()


def main():
    b.lease()
    task,*keys = sys.argv[1:]
    if task in ('build','stage','append','install','assemble'):
        configure()
        for key,action in [('stage',stage),('append',b.append),('install',install),('assemble',assemble)]:
            if task in ('build',key):
                print(key,flush=True)
                action()
    elif task == 'check':
        from qualify_r54 import check
        check(keys[0])
    elif task == 'suite':
        from qualify_r54 import gates
        sys.argv[2:] = keys or gates()
        parent.main(__file__)
    elif task == 'publish':
        from qualify_r54 import publish
        publish()
    else:
        raise ValueError(task)


def install():
    def pins(path):
        data = read(path)
        if path == m.HERE/'pinned.json':
            data.update(read(HERE/'relocated.json'))
        return data
    with patch.object(m,'read',pins):
        m.install()
    roster.prepare_cpu(W)
    for name in ('Hulk','Cartman','EarthwormJim'):
        path = W/'build/extra_characters'/name/'main.asm'
        line, = [s for s in path.read_text().splitlines()
                 if s.startswith('Character.set_costume_shield_colors(')]
        m.change(path,line,'scope '+name+'Shield {\n'+line+'\n}')
    marker = '        li      t3, 0x2E090'
    flash = ''.join(f'        li      t3, 0x{ref:X}\n        beq     t2, t3, _shared\n        nop\n'
                    for host in HOSTS.values() for ref in (host,host+0x860))
    m.change(W/'src/CharacterSelect.asm',marker,flash+marker)


def assemble():
    # The old minimum-size write now lands inside Tall's THROW_B. The
    # injected ROM already spans 72 MiB before the boot payload is added.
    assert (W/'smashremix/roms/original_extra.z64').stat().st_size == 0x04800000
    m.change(W/'main.asm','// rom size = 64MB\norigin 0x3E7FFFF\ndb 0x00',
             '// The injected image already exceeds 64 MiB.')
    b.assemble()
    assert digest(C/ROM) == CARTRIDGE, 'R54 cartridge differs from the release'
    os.link(C/ROM,D/NAME)
    print(D/NAME,CARTRIDGE,flush=True)


if __name__ == '__main__':
    sys.modules['release'] = sys.modules[__name__]
    main()
