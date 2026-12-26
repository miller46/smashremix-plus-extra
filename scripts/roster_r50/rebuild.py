"""Materialize the R50 sources from the committed tree and assemble in a private folder."""
import argparse
import contextlib
from datetime import datetime
import builder as build
from builder import A, HERE, ROOT, RELEASE, ROM, b, digest, hashlib, os, shutil, subprocess, write

VANILLA = '15592e79d3c5295cef4371d4992f0bd25bec2102fc29644c93e682f7ea99ef3d'
PATCHED = 'cf2e1875a9b136975e03799feb1ef38d1c351ec153017ce077e3092c72627846'
CARTRIDGE = '4cc7ebfce8b8410109b989a93da73accd2d2efad932c59786efd7c743a0e9f92'
SUBMODULE = 'c29554f787d68512ffda3b792682b8036435b036'


@contextlib.contextmanager
def blobs(folder, revision):
    """Read original Git bytes independent of checkout newline settings."""
    with subprocess.Popen(['git', 'cat-file', '--batch'], cwd=folder,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as process:
        def read(path):
            process.stdin.write(f'{revision}:{path}\n'.encode())
            process.stdin.flush()
            header = process.stdout.readline().split()
            if len(header) != 3 or header[1] != b'blob':
                raise ValueError(f'Missing tracked input {path} in {folder}')
            raw = process.stdout.read(int(header[2]))
            assert process.stdout.read(1) == b'\n'
            return raw
        try:
            yield read
        finally:
            process.stdin.close()
            assert process.wait(timeout=20) == 0


def stage():
    base = ROOT / 'smashremix'
    vanilla = base / 'roms/ssb.rom'
    if not vanilla.is_file() or digest(vanilla) != VANILLA:
        raise SystemExit(f'Expected an unmodified USA ssb.rom at {vanilla} (SHA-256 {VANILLA})')
    pinned = subprocess.check_output(['git', 'rev-parse', 'HEAD:smashremix'], cwd=ROOT, text=True)
    assert pinned.strip() == SUBMODULE, 'Expected pinned Remix submodule'
    work, out = build.W, build.OUT
    work.mkdir(parents=True)
    out.mkdir()
    packages = {}
    with blobs(ROOT, 'HEAD') as local, blobs(base, SUBMODULE) as remix:
        for line in local('scripts/roster_r50/inputs.tsv').decode().splitlines():
            expected, key, source = line.split('\t')
            path, _, option = (key if source == '-' else source).partition('|')
            assert option in ('', 'crlf') or option.startswith('crlf:')
            raw = remix(path.removeprefix('smashremix/')) if path.startswith('smashremix/') else local(path)
            if option.startswith('crlf:'):
                # A few assembler files had mixed endings. Keep just their
                # exceptional LF line numbers, without duplicating the source.
                exceptions = set(map(int, option[5:].split(',')))
                rows = raw.split(b'\n')
                raw = b''.join(line + (b'\n' if i in exceptions else b'\r\n')
                               for i, line in enumerate(rows[:-1], 1)) + rows[-1]
            elif option == 'crlf':
                raw = raw.replace(b'\n', b'\r\n')
            assert hashlib.sha256(raw).hexdigest() == expected, key
            if key.startswith('extra_characters/'):
                _, name, rel = key.split('/', 2)
                packages.setdefault(name, {})[rel] = expected
            file = work / key
            if key.startswith('extra_characters/') and key.endswith(('.blend', '.json')):
                # Verify matched authoring assets in Git. The appender only
                # needs the exported fighter assets in its scratch space.
                continue
            if key.startswith('build/'):
                file = build.OLD / 'workspace' / key
            assert file.resolve().is_relative_to(build.DEST.resolve())
            file.parent.mkdir(parents=True, exist_ok=True)
            with file.open('xb') as stream:
                stream.write(raw)
        # The manifest carries the fixed selector for every new roster. Only
        # exact historical rebuilds need the original, byte-identical source.
        if build.RELEASE in (RELEASE, 'EXTRA35-20261225R51-POLISH-SRAM96.z64'):
            from scripts.cpu_attack_slots.install import restore_for_archive
            restore_for_archive(work)
        roms = work / 'smashremix/roms'
        shutil.copyfile(vanilla, roms/'ssb.rom')
        for name in ('xdelta.exe', 'original.xdelta'):
            (work/'smashremix'/name).write_bytes(remix(name))
        subprocess.run([work/'smashremix/xdelta.exe', '-d', '-s', 'roms/ssb.rom',
                        'original.xdelta', 'roms/original.z64'], cwd=work/'smashremix',
                       check=True, timeout=120)
        assert digest(roms/'original.z64') == PATCHED
    assert len(packages) == 35
    write(out/'sources.json', packages)
    processor = work/'smashremix_extra/character/processor.py'
    code = processor.read_bytes().replace(rb'FILE_(\d)}', rb'FILE_(\d+)}')
    assert code.count(rb'FILE_(\d+)}') == 1
    processor.write_bytes(code)


def main():
    b.lease()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs-only', action='store_true', help='Check and unpack inputs without building.')
    parser.add_argument('--resume', help='Continue a previous inputs-only directory below artifacts.')
    args = parser.parse_args()
    dest = args.resume or datetime.now().strftime('roster-r50-rebuild-%Y%m%d-%H%M%S')
    assert dest.startswith('roster-r50-rebuild-') and (A / dest).resolve().parent == A.resolve()
    build.DEST = b.DEST = A / dest
    build.W = b.W = b.DEST / 'workspace'
    build.OUT = b.OUT = b.DEST / 'candidate'
    build.OLD = b.DEST / 'overrides'
    print('Build folder', b.DEST, flush=True)
    build.configure()
    b.stage = stage
    if not args.resume:
        build.prepare()
    else:
        assert (b.W/'roster-r50.ready').read_text() == '35'
    if args.inputs_only:
        return
    b.append()
    build.install()
    assemble()


def assemble():
    b.assemble()
    image = b.OUT / ROM
    assert digest(image) == CARTRIDGE, 'Assembled ROM differs from the qualified R50 image'
    os.link(image, b.DEST / RELEASE)
    print(b.DEST / RELEASE, CARTRIDGE, flush=True)


if __name__ == '__main__':
    main()
