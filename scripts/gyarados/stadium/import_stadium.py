"""Extract the rigid Stadium bind and diffuse maps without resampling."""
from body import *
lease()
import json,struct,io,hashlib
import numpy as np
from pathlib import Path
from PIL import Image
b=Path('artifacts/incoming/stadium-preferred-20261129/pokemon-stadium/130-gyarados.glb').read_bytes()
assert hashlib.sha256(b).hexdigest()=='5b1067839ca9b2467e721d2cfc821932afe77f646aa05cd09d3c36c8b1c21a02'
n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);buf=b[28+n:]
def block(i):
 v=g['bufferViews'][i];return buf[v.get('byteOffset',0):][:v['byteLength']]
def acc(i):
 a=g['accessors'][i]
 return np.frombuffer(block(a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)

SRC.mkdir(parents=True,exist_ok=True)
points=np.array([v['translation'] for v in g['nodes'][1:51]])
assert np.allclose(acc(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4),np.eye(4))
def matrix(node):
 x,y,z,w=node['rotation']
 a=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 return (np.eye(3)+2*(w*a+a@a))*node['scale']
matrices=np.stack([matrix(node) for node in g['nodes'][1:51]])
rows=[]
for m in g['meshes']:
 p=m['primitives'][0];a=p['attributes'];J=acc(a['JOINTS_0'])[:,0];V=np.einsum('nij,nj->ni',matrices[J],acc(a['POSITION']))+points[J];I=acc(p['indices']).reshape(-1,3);uv=acc(a['TEXCOORD_0'])
 assert np.all(acc(a['WEIGHTS_0'])[:,0]==1)
 mat=p['material']
 tex=g['materials'][mat]['pbrMetallicRoughness']['baseColorTexture']['index']
 im=Image.open(io.BytesIO(block(g['images'][g['textures'][tex]['source']]['bufferView'])))
 im.save(SRC/f'{mat}.png')
 for i in I:rows.append([mat,J[i].tolist(),V[i].tolist(),uv[i].tolist()])
assert len(rows)==701
write(SRC/'faces.json',rows)
write(PKG/'stadium.json',dict(source=str(Path('artifacts/incoming/stadium-preferred-20261129/pokemon-stadium/130-gyarados.glb')),sha256=hashlib.sha256(b).hexdigest(),origin=g['extras'],animations=[a['name'] for a in g['animations']],bind=points.tolist(),triangles=len(rows)))
