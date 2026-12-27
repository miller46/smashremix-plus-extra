"""One-time importer for Jack's iOS Avengers OBJ. Keep the unmodified files local."""
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT/'artifacts/hulk'
PKG = ROOT/'extra_characters/Hulk'
BASE = PKG.parent/'_BaseHuman'
NAME = 'Hulk'
SOURCE = WORK/'input/M-FF_iOS_HERO_Robert_Banner_Hulk_Avengers'
SCALE = 1.17
sys.path[:0] = [str(ROOT), str(ROOT/'scripts/base_human')]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False)+'\n', encoding='utf8', newline='\n')


def read_obj():
    v, uv, faces, groups = [], [], [], {}
    for line in next(SOURCE.glob('*.obj')).read_text().splitlines():
        a = line.split()
        if a[0]=='v':
            v.append(tuple(map(float,a[1:])))
        if a[0]=='vt':
            uv.append(tuple(map(float,a[1:])))
        if a[0]=='usemtl' and a[-1].endswith('_A'):
            break  # Detached scenery. Keep only the skin and its fists.
        if a[0]=='f':
            row = [tuple(int(n)-1 for n in p.split('/')) for p in a[1:]]
            g = {i for i,j in row}
            for i,j in row:
                g.update(groups.get(i,()))
            for i in g:
                groups[i] = g
            faces.append(row)
    assert len(faces)==1776
    for row in faces:
        yield min(groups[row[0][0]]), [v[i] for i,j in row], [uv[j] for i,j in row]


# The face gets its own tile. UV islands may share a rectangle but a triangle
# must never cross a tile boundary. Each native load fits 4 KiB of TMEM.
TILES = [(0,163,79,256), (74,197,146,256), (0,0,183,181), (130,110,256,256),
         (44,73,158,176), (204,2,255,125), (158,0,207,88), (74,172,122,208),
         (176,84,208,112), (143,237,178,254), (55,0,95,15), (0,0,256,256)]


def region(index, uv):
    for k in ([2] if index==0 else [3] if index in (156,158) else [4] if index==260 else
              [6] if index in (150,152) else [5,7] if index in (93,131,98,136) else
              [0,1,5,7,8,9,10,3,2,11]):
        x,y,r,b = TILES[k]
        coords = [((u*256-x)/(r-x), (b-(1-v)*256)/(b-y)) for u,v in uv]
        if all(-.001<=q<=1.001 for pair in coords for q in pair):
            return k,coords
    raise ValueError((index,uv))


def prepare():
    import numpy as np
    from PIL import Image
    from review import floats,encode,render
    z = Path.home()/'Downloads/Mobile - Marvel Future Fight - Heroes - Hulk (Avengers)(1).zip'
    assert sha(z)=='1b2d9f2a9cedce35ac04f58b2079e310a40d17c8ebf52f520954843f2df455df'
    write(PKG/'source.json',dict(archive=z.name,sha256=sha(z),platform='iOS',ripper=None,
            files={f.name:sha(f) for f in SOURCE.iterdir()},library=sha(BASE/'motions.blend')))
    im=Image.open(next(SOURCE.glob('*Body_D.png'))).convert('RGB')
    # The mobile shader supplies most of the lighting. Bake a brighter green
    # diffuse response for unlit RGBA16, retaining teeth, brows and trouser seams.
    rgb=np.asarray(im,dtype=float)
    leaf=(rgb[:,:,1]>rgb[:,:,0]*1.08)&(rgb[:,:,1]>rgb[:,:,2]*1.2)
    gain=np.where(leaf[:,:,None],[1.39,1.83,1.45],[1.46,1.39,1.65])
    baked=Image.fromarray(np.minimum(255,rgb*gain).astype('uint8'))
    for i,box in enumerate(TILES):
        size=(64,32) if box[2]-box[0]>box[3]-box[1] else (32,64)
        baked.crop(box).resize(size,Image.Resampling.LANCZOS).convert('RGBA').save(WORK/f'tile{i}.png')
    vs,cs,ms=[],[],[]
    for i,points,coords in read_obj():
        region(i,coords)
        for (x,y,z),(s,t) in zip(points,coords):
            cs.extend((len(vs),s*256,(1-t)*256,255,255,255))
            vs.append((0,x*275,(y-.052)*275,z*275))
        ms.append(0)
    mesh=dict(verts=floats(vs),corners=floats(cs),material=encode(bytes(ms)),scale=SCALE,
              atlas=[dict(w=256,h=256,rgb=encode(im.tobytes()))])
    actor=dict(name='Avengers',mesh=mesh,clips={'REST':dict(n=1,world=floats(np.tile(np.eye(4)[:3],(25,1,1))) )})
    write(WORK/'source.json',actor)
    pics=render(dict(actors=[actor],width=400,height=400,ground=373,scale=.43,studio=True),
                [(0,'REST',0,a) for a in (0,-90)])
    plate=Image.new('RGB',(800,400))
    for i,p in enumerate(pics):
        plate.paste(p,(400*i,0))
    plate.save(WORK/'source.png')


if __name__=='__main__':
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    prepare()
