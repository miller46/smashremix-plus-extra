"""Stadium rigid mesh, texture conversion and fighter-specific pivots."""
import sys, json, os, hashlib, struct
from pathlib import Path
import numpy as np
from math import sin, cos, pi
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
OUT=ROOT/'artifacts/dragonite/stadium'
SRC=OUT/'source'
PKG=ROOT/'extra_characters/Dragonite'
ABI=ROOT/'extra_characters/DrMundo'
ROM=ROOT/'smashremix/roms/original.z64'
# Positive Z points at the opponent. Wings occupy the two clavicle slots.
xyz=np.array([(0,400,0),(0,400,0),(0,400,0), (72,716,-103),(184,623,-2),(287,658,-2),(407,657,-7),
 (0,743,-2),(0,806,22),(-72,716,-103),(-184,623,-2),(-287,658,-2),(-407,657,-7),(-407,657,-7),
 (0,796,203),(0,251,-138),(169,246,0),(195,142,80),(192,73,-30),(192,73,-30),
 (-169,246,0),(-169,246,0),(-195,142,80),(-192,73,-30),(-192,73,-30),(0,0,0)],float)
tip=np.array([0,791,206])
def rx(t):return np.array([[1,0,0],[0,cos(t),-sin(t)],[0,sin(t),cos(t)]])
def ry(t):return np.array([[cos(t),0,sin(t)],[0,1,0],[-sin(t),0,cos(t)]])
def rz(t):return np.array([[cos(t),-sin(t),0],[sin(t),cos(t),0],[0,0,1]])
def read(path):return json.loads(path.read_bytes())
def write(path,data):path.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def lease():assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
def setup():
    p=read(ABI/'native-original-profile.json')
    rot=[]
    for i,j in enumerate(p['joints']):
        b=j['bind_local']
        parent=j['parent']
        r=rot[parent] if i else np.eye(3)
        x,y,z=b['rotation_radians']
        rot.append(r@rz(z)@ry(y)@rx(x))
        if i!=13:b['translation']=(r.T@(xyz[i]-(xyz[parent] if i else 0))).tolist()
    return p,np.stack(rot)
profile,R=setup()
parent=[j['parent'] for j in profile['joints']]

def textures():
    from PIL import Image
    return [np.asarray(Image.open(SRC/f'{i}.png').convert('RGB')) for i in range(12)]

def mesh(fit=True):
    for mat,joints,v,uv in read(SRC/'faces.json'):
        a=max(joints); pts=np.array(v,float)
        if a>=35:j=8
        elif a==34:j=2
        elif a>=30:j=4
        elif a>=26:j=10
        elif a>=23:j=3
        elif a>=20:j=9
        elif a>=17:j=2
        elif a==14:j=19
        elif a>=12:j=16
        elif a==9:j=24
        elif a>=7:j=21
        elif a>=2:j=15
        else:j=2
        if fit and j==15:
            # Recurve the tail around the far hip to leave room for the camera.
            d=np.maximum(0,-pts[:,2]-180)
            pts[:,0]+=d*d*.00058; pts[:,2]+=d*d*.00041
            pts[:,1]+=d*(.00052*d-.33)
        normal=np.cross(pts[1]-pts[0],pts[2]-pts[0])
        light=np.dot(normal/np.maximum(np.linalg.norm(normal),1),[-.17,.75,.35])
        shade=int(np.clip(round((226+light*38)/8)*8,184,255))
        yield j,pts,np.array(uv),mat,shade
    if not fit:return
    # Rigid shells cover the original cross-joint strips when a limb swings.
    def shell(j,c,r,mat=0):
        def vertex(a,b):
            return np.array(c)+r*np.array([cos(a)*sin(b),cos(b),sin(a)*sin(b)])
        for k in range(8):
            for m in range(4):
                a=k*pi/4;b=m*pi/4;d=pi/4
                q=[vertex(a,b),vertex(a+d,b),vertex(a+d,b+d),vertex(a,b+d)]
                for idx in ((0,1,2),(0,2,3)):
                    if (m==0 and idx[1]==1) or (m==3 and idx[1]==2):continue
                    # Keep the seams in the ochre range of the adjoining torso.
                    # Sampling the limb highlight here painted a pale hip band.
                    pts=np.array([q[t] for t in idx])
                    normal=(pts.mean(axis=0)-c)/np.square(r)
                    normal/=np.linalg.norm(normal)
                    light=np.dot(normal,[-.17,.75,.35])
                    shade=int(np.clip(round((224+light*21)/8)*8,200,240))
                    yield j,pts,np.tile([.055,.89],(3,1)),mat,shade
    yield from shell(2,[0,755,10],[98,101,96],4)
    yield from shell(2,[0,264,-149],[157,141,134],4)
    for sign in [-1,1]:
        yield from shell(2,[sign*165,622,0],[84,88,79],4)
        yield from shell(2,[sign*146,252,-10],[133,153,155],4)
        yield from shell(16 if sign==1 else 21,[sign*191,90,-25],[85,77,92],4)

def pack():
    from scripts.blitz_humanoid.profile import read_donor
    from scripts.blitz_humanoid.model import build_model
    from scripts.blitz_humanoid.textures import validate_texture
    tiles=[];tris=[]
    for im in textures():
        h,w=im.shape[:2]
        r,g,b=(im.astype(np.uint16)>>3).transpose(2,0,1)
        tile=dict(width=w,height=h,extension='EXTEND',filter='Closest',alpha=False,
                  rgba16=((r<<11)|(g<<6)|(b<<1)|1).astype('>u2').tobytes())
        validate_texture(tile);tiles.append(tile)
    for j,pts,st,mat,l in mesh():
        pos=np.rint((pts-xyz[j])@R[j]).astype(int)
        if not np.cross(pos[1]-pos[0],pos[2]-pos[0]).any():continue
        st[:,1]=1-st[:,1]
        tris.append(dict(joint=j,vertices=pos.tolist(),texture=tiles[mat],uv=st.tolist(),color=(l,l,l,255)))
    _,main,base=read_donor(ROM)
    (OUT/'main.bin').write_bytes(main);(OUT/'character.bin').write_bytes(base)
    return build_model(profile,main,base,tris)
if __name__=='__main__':
    lease()
    write(PKG/'profile.json',profile)
    main,raw,info=pack()
    (OUT/'base.bin').write_bytes(main);(PKG/'character.bin').write_bytes(raw)
    write(OUT/'model.json',info)
    print(len(raw),info['triangles'],info['joints_with_geometry'])
    from view import actor,raster,sheet
    pics=raster([actor(True),actor()],[(i,'rest',0,d) for i in (0,1) for d in (0,-90)],402,.174,.79)
    sheet(pics,2,OUT/'fit.png',['Stadium / front','Stadium / side','Fitted / front','Fitted / side'])
