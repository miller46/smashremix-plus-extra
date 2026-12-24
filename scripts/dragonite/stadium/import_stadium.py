"""Extract the rigid Stadium bind and diffuse maps without resampling."""
from body import *
lease()
import json,struct,io,hashlib
import numpy as np
from pathlib import Path
from PIL import Image
b=Path('artifacts/incoming/stadium-preferred-20261129/pokemon-stadium/149-dragonite.glb').read_bytes()
assert hashlib.sha256(b).hexdigest()=='78eb3accf4365043c8c7ca196eaa7cea56e8e04f3cd451436ffebda182a03d0e'
n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);buf=b[28+n:]
def block(i):
 v=g['bufferViews'][i];return buf[v.get('byteOffset',0):][:v['byteLength']]
def acc(i):
 a=g['accessors'][i]
 return np.frombuffer(block(a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)

SRC.mkdir(exist_ok=True)
points=np.array([v['translation'] for v in g['nodes'][1:42]])
assert all(v['rotation']==[0,0,0,1] for v in g['nodes'][1:42])
rows=[]
for m in g['meshes']:
 p=m['primitives'][0];a=p['attributes'];J=acc(a['JOINTS_0'])[:,0];V=acc(a['POSITION'])+points[J];I=acc(p['indices']).reshape(-1,3);uv=acc(a['TEXCOORD_0'])
 assert np.all(acc(a['WEIGHTS_0'])[:,0]==1)
 mat=p['material']
 tex=g['materials'][mat]['pbrMetallicRoughness']['baseColorTexture']['index']
 im=Image.open(io.BytesIO(block(g['images'][g['textures'][tex]['source']]['bufferView'])))
 im.save(SRC/f'{mat}.png')
 for i in I:rows.append([mat,J[i].tolist(),V[i].tolist(),uv[i].tolist()])
assert len(rows)==679
write(SRC/'faces.json',rows)
write(PKG/'stadium.json',dict(source=str(Path('artifacts/incoming/stadium-preferred-20261129/pokemon-stadium/149-dragonite.glb')),sha256=hashlib.sha256(b).hexdigest(),origin=g['extras'],animations=[a['name'] for a in g['animations']],bind=points.tolist(),triangles=len(rows)))
