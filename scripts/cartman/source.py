"""Jack's N64 OBJ. The original download is only needed for a new import."""
from pathlib import Path
import hashlib
import json
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
NAME = 'Cartman'
WORK = ROOT/'artifacts/cartman'
PKG = ROOT/'extra_characters'/NAME
BASE = PKG.parent/'_BaseHuman'
ARCHIVE = Path(r'C:\Users\jack\.codex\codex-remote-attachments\01a2b992-6bec-7132-826f-6623a23328c5\94DFF079-6CE5-43B0-B070-E8C2420CB3D1\1-Nintendo-64-South-Park-Playable-Characters-Cartman.zip')
SOURCE = WORK/'input/Cartman'
UNIT = 14
SCALE = .73
sys.path[:0] = [str(ROOT), str(ROOT/'scripts/base_human')]


def write(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False)+'\n', encoding='utf8', newline='\n')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def faces():
    v,uv,rows,group=[],[],[],{}
    for line in (SOURCE/'cartman.obj').read_text().splitlines():
        a=line.split()
        if not a: continue
        if a[0]=='v': v.append(tuple(map(float,a[1:])))
        if a[0]=='vt': uv.append(tuple(map(float,a[1:])))
        if a[0]=='usemtl': mat=a[1][8:]
        if a[0]=='f':
            row=[tuple(int(n)-1 for n in t.split('/')[:2]) for t in a[1:]]
            g={i for i,j in row}
            for i,j in row: g.update(group.get(i,()))
            for i in g: group[i]=g
            rows.append((mat,row))
    assert len(rows)==212
    for mat,row in rows:
        owner={0:8,10:2,14:19,34:24}[min(group[row[0][0]])]
        pts=[v[i] for i,j in row]
        if owner==2 and max(abs(x) for x,y,z in pts)>26:
            owner=6 if pts[0][0]>0 else 12
        # Chin UVs exceed the tile at its plain skin-colored edges.
        coords=[tuple(max(0,min(1,q)) for q in uv[j]) for i,j in row]
        yield owner,pts,mat,coords


def prepare(archive):
    from PIL import Image,ImageDraw,ImageFont
    import numpy as np
    from review import encode,floats,render
    assert archive.is_absolute() and sha(archive)=='5e04af63153f7c86c89e7c18328606aca80d0a29d3220dfab67c3c4625bdfe62'
    with ZipFile(archive) as z:
        for name in z.namelist():
            if name.endswith('/'): continue
            path=SOURCE.parent/name
            assert path.resolve().is_relative_to(SOURCE.resolve())
            path.parent.mkdir(parents=True,exist_ok=True)
            if not path.exists(): path.write_bytes(z.read(name))
            assert path.read_bytes()==z.read(name)
    write(PKG/'source.json',dict(archive=archive.name,sha256=sha(archive),game='South Park (Nintendo 64)',
          credit='Hell Inspector (Hawkodile), per Cartman/README.txt',
          files={p.relative_to(SOURCE).as_posix():sha(p) for p in sorted(SOURCE.rglob('*')) if p.is_file()}))
    atlas=[]
    keys=['body','chin','eyes','mouth']
    for key in keys+['mouth_8','eyes_5','mouth_11','body_blue','body_green','body_yellow']:
        suffix='_1' if key in ('mouth','eyes') else ''
        f=(SOURCE/'Alt Colors' if key.startswith('body_') else SOURCE)/('cartman_'+key+suffix+'.png')
        im=Image.open(f).convert('RGB')
        atlas.append(dict(w=im.width,h=im.height,rgb=encode(im.tobytes())))
        if im.height==64: im=im.resize((64,32),Image.Resampling.NEAREST)
        im.convert('RGBA').save(WORK/f'{key}.png')
    vs,cs,ms=[],[],[]
    for owner,points,mat,uv in faces():
        i=keys.index(mat)
        for (x,y,z),(u,v) in zip(points,uv):
            cs.extend((len(vs),u*atlas[i]['w'],(1-v)*atlas[i]['h'],255,255,255))
            vs.append((0,x*UNIT,(y-.065)*UNIT,z*UNIT))
        ms.append(i)
    mesh=dict(verts=floats(vs),corners=floats(cs),material=encode(bytes(ms)),scale=SCALE,atlas=atlas)
    actor=dict(name='South Park 64',mesh=mesh,clips={'REST':dict(n=1,world=floats(np.tile(np.eye(4)[:3],(25,1,1))))})
    write(WORK/'source.json',actor)
    pics=render(dict(actors=[actor],width=420,height=365,ground=340,scale=.60,studio=True),
                [(0,'REST',0,a) for a in (0,-90)])
    plate=Image.new('RGB',(840,365))
    for i,p in enumerate(pics): plate.paste(p,(420*i,0))
    plate.save(WORK/'source.png')
    # A red tin with a cream band, bold outlined digits and silver lip.
    im=Image.new('RGBA',(64,32),'#c62122')
    d=ImageDraw.Draw(im)
    d.rectangle((0,6,63,26),fill='#ffd646')
    font=ImageFont.truetype('ariblk.ttf',18)
    d.text((32,15),'4000',anchor='mm',font=font,fill='#13244c')
    im.save(WORK/'tin.png')


if __name__=='__main__':
    prepare(ARCHIVE)
