"""Read the supplied Blender 2.75 Collada export without a Collada plugin."""
from pathlib import Path
import hashlib
import json
import xml.etree.ElementTree as ET
from zipfile import ZipFile
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/optimus'
ZIP=Path.home()/'Downloads/PC _ Computer - Transformers_ Devastation - Autobots - Optimus Prime.zip'
ARCHIVE_SHA='3a7bf65bb514fd614cd4ba48c236ab0e9edfe8f9f9446bf191b9f759ce471da0'
DATA=OUT/'Optimus'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def read():
    if sha(ZIP)!=ARCHIVE_SHA:
        raise ValueError('Expected the original Devastation Optimus source archive')
    with ZipFile(ZIP) as archive:
        for f in archive.namelist():
            if f.startswith('Optimus/') and Path(f).suffix in ('.png','.dae'):
                archive.extract(f,OUT)
    xml=ET.fromstring((DATA/'Optimus.dae').read_bytes())
    for element in xml.iter():
        element.tag=element.tag.split('}')[-1]
    tex={x.get('id').replace('-effect','-material'):int(x.find('.//init_from').text.split('_')[1]) for x in xml.findall('.//effect')}
    for c in xml.findall('.//controller')[:16]:
        skin=c.find('skin')
        mesh=xml.find(".//geometry[@id='%s']/mesh"%skin.get('source')[1:])
        def arr(node,dtype=float):
            return np.fromstring(node.text,sep=' ',dtype=dtype)
        v,n,uv=[arr(x).reshape(-1,k) for x,k in zip(mesh.findall('./source/float_array'),(3,3,2))]
        m=arr(skin.find('bind_shape_matrix')).reshape(4,4)
        v=(v@m[:3,:3].T+m[:3,3])[:,[0,2,1]]*[1,1,-1]
        p=mesh.find('polylist')
        assert set(arr(p.find('vcount')))=={3}
        indices=arr(p.find('p'),int).reshape(-1,3,len(p.findall('input')))
        faces=indices[:,:,0]
        uv=uv[indices[:,:,2]]
        joints=skin.find('.//Name_array').text.split()
        vw=skin.find('vertex_weights')
        weights=arr(skin.findall('./source/float_array')[-1])
        assigns=arr(vw.find('v'),int).reshape(-1,2)
        groups=[]
        for a in np.split(assigns,np.cumsum(arr(vw.find('vcount'),int))[:-1]):
            groups.append(joints[a[np.argmax(weights[a[:,1]]),0]] if len(a) else 'None')
        owner=np.array(groups)[faces]
        owner=np.where(owner[:,1]==owner[:,2],owner[:,1],owner[:,0])
        tid=tex[p.get('material')]
        yield c.get('id')[9:-5],v[faces],uv,owner,tid

if __name__=='__main__':
    data=list(read())
    for name,f,uv,owner,tid in data:
        print(name,tid,uv.min(),uv.max())
        for j in sorted(set(owner)):
            p=f[owner==j].reshape(-1,3)
            if len(p)<3 or j.startswith(('Index','Ring','Thumb','Pinky','Middle')):continue
            print(j,len(p)//3,p.min(0).round(2),p.max(0).round(2))
    print(sha(ZIP))
