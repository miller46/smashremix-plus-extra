"""Read only the selected OBJ pair. Keep the downloaded source in ignored storage."""
from pathlib import Path
import hashlib
import json
import re
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT/'artifacts/jim'
STOCK = WORK/'source'
PKG = ROOT/'extra_characters/EarthwormJim'
BASE = ROOT/'extra_characters/_BaseHuman'
NAME = PKG.name


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, indent=2)+'\n', encoding='utf8', newline='\n')


def extract(downloads):
    files = {}
    for label in ('Characters - Earthworm Jim', "Weapons - Earthworm Jim's Ray Gun"):
        path = downloads/('Nintendo 64 - Earthworm Jim 3D - '+label+'.zip')
        with ZipFile(path) as archive:
            for member in archive.namelist():
                if 'Plasma Blaster' in member or member.endswith('/'):
                    continue
                target = Path(archive.extract(member, STOCK))
                files[member] = sha(target)
        files[path.name] = sha(path)
    write(PKG/'provenance.json', dict(game='Earthworm Jim 3D (Nintendo 64)', files=files,
          source='Local uploads from Jack. No ripper credit in the selected OBJ pair.',
          extraction='ZipFile, OBJ and UVs from both archives. Plasma Blaster excluded.'))


def read_obj(gun=False):
    path, = STOCK.rglob("Earthworm Jim's Ray Gun.obj" if gun else 'Earthworm Jim.obj')
    v, uv, parts = [], [], []
    for line in path.read_text().splitlines():
        tokens = line.split()
        if not tokens:
            continue
        tag = tokens.pop(0)
        if tag == 'v':
            v.append(tuple(map(float, tokens)))
        elif tag == 'vt':
            uv.append(tuple(map(float, tokens)))
        elif tag == 'o':
            index = int(tokens[0].partition('.')[2] or '0')
        elif tag == 'usemtl':
            mat = path.parent/'Textures'/re.search(r'_([^_]+\.png)', tokens[0])[1]
            assert mat.exists(),mat
        elif tag == 'f':
            corners = [p.split('/') for p in tokens]
            assert len(corners) == 3
            parts.append((index, mat, [v[int(p[0])-1] for p in corners],
                          [uv[int(p[1])-1] for p in corners]))
    return parts


if __name__ == '__main__':
    extract(Path.home()/'Downloads')
