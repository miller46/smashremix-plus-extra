"""Build the removable shield artwork study without changing the fighter or model."""
import os
from body import Model, mesh, REST, Y, OUT, json, Path, np

assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
here=Path(__file__).resolve().parent
dest=OUT.parent/'shields'
dest.mkdir(exist_ok=True,parents=True)
model=Model()
actor=mesh(model)
actor['uv']={}
for face, (i,j,k,key) in zip(actor['f'],model.faces):
    if model.vert[i][0]!=6:
        continue
    if key in ('sun','sunglow','pale'):
        face.append('original')
    elif key=='navy':
        face.append('face')
        for index in (i,j,k):
            _,x,y,z=model.vert[index]
            actor['uv'][index]=[.5+x/240,.5-(y+9)/240]
assert len(actor['uv'])==60
actor['poses']['Detail']=(np.array(actor['poses']['Bind'])-REST[6]+Y*9).tolist()
actor['shield']=[i for i,(j,*_) in enumerate(model.vert) if j==6]
actor['poses'].pop('Bind')
actor['poses'].pop('Fitting')
html=(here/'shields.html').read_text(encoding='utf8')
html=html.replace('/*RASTER*/',(here/'draw.js').read_text(encoding='utf8'))
html=html.replace('/*MOTIFS*/',(here/'motifs.js').read_text(encoding='utf8'))
(dest/'index.html').write_text(html.replace('/*MODEL*/',json.dumps(actor,separators=(',',':'))),encoding='utf8')
print('Wrote',dest/'index.html')
