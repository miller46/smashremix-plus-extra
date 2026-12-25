"""Stadium rigid mesh, texture conversion and fighter-specific pivots."""
import sys, json, os, hashlib, struct
from pathlib import Path
import numpy as np
from math import sin, cos, pi
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
OUT=ROOT/'artifacts/gyarados/stadium'
SRC=OUT/'source'
PKG=ROOT/'extra_characters/Gyarados'
ABI=ROOT/'extra_characters/DrMundo'
ROM=ROOT/'smashremix/roms/original.z64'
# Side camera looks down X. Rebase the first ventral plate on the stage.
def fitted(v):return (np.array(v)-[0,541,110])*.785
src=fitted(json.loads((PKG/'stadium.json').read_bytes())['bind'])
xyz=src[[1,1,3,4,8,8,8,5,8,6,11,16,8,8,1,38,39,40,41,43,44,44,46,47,48,0]].copy()
xyz[0]=[0,400,0];xyz[25]=0
# 20 is the invisible branch root. The four visible rings on this branch
# hinge at their own Stadium sockets, including the fan at 48.
xyz[4]=src[34]  # Stadium lower jaw hinge
xyz[5]=xyz[6]=xyz[12]=xyz[13]=tip=fitted([0,1140,965])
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
    return [np.asarray(Image.open(SRC/f'{i}.png').convert('RGB').resize((16,32) if i in (0,2,15,16,17,22) else (32,16) if i in (8,10) else Image.open(SRC/f'{i}.png').size,Image.Resampling.NEAREST)) for i in range(25)]
def owner(i):
    if i<3:return 1
    if i<6:return {3:2,4:3,5:7}[i]
    if i<=7 or i==36:return 9
    if 11<=i<=20:return 10 if i<16 else 11
    if i in (30,31,34,35):return 4
    if i<38:return 8
    return {38:15,39:16,40:17,41:18,42:18,43:19,44:21,45:21,46:22,47:23,48:24,49:24}[i]
def mesh(fit=True):
    for mat,joints,v,uv in read(SRC/'faces.json'):
        a=max(joints);j=owner(a)
        if set(joints)=={8,32}:j=8
        pts=fitted(v)
        normal=np.cross(pts[1]-pts[0],pts[2]-pts[0])
        light=np.dot(normal/np.maximum(np.linalg.norm(normal),1),[-.30,.68,.32])
        shade=(240 if light>-.25 else 207) if mat in (3,14,18,20) else 238
        yield j,pts,np.array(uv),mat,shade
    if not fit:return
    # Recessed scale collars behind rigid cross-joint strips.
    for j,r in [(2,110),(3,109),(7,111),(9,116),(8,135),(15,95),(16,89),
                (17,83),(18,78),(19,66),(21,58),(22,47),(23,39),(24,28)]:
        def edge(i,b):
            a=i*pi/4
            return xyz[j]+r*np.array([sin(b)*cos(a),cos(b),sin(b)*sin(a)])
        for i in range(8):
            for k in range(3):
                a,b=k*pi/3,(k+1)*pi/3
                v=[edge(i,a),edge(i,b),edge(i+1,b),edge(i+1,a)]
                for idx in [(0,1,2),(0,2,3)]:
                    if (k==0 and idx[1]==2) or (k==2 and idx[1]==1):continue
                    pts=np.stack([v[x] for x in idx])
                    yield j,pts,np.full((3,2),.45),3,207
def pack():
    from scripts.blitz_humanoid.profile import read_donor
    from scripts.blitz_humanoid.model import build_model
    from scripts.blitz_humanoid.textures import validate_texture
    tiles=[];tris=[]
    from PIL import Image
    for index,im in enumerate(textures()):
        alpha=(np.asarray(Image.open(SRC/f'{index}.png').convert('RGBA').resize((im.shape[1],im.shape[0]),Image.Resampling.NEAREST))[:,:,3]>127).astype(np.uint16)
        h,w=im.shape[:2]
        r,g,b=(im.astype(np.uint16)>>3).transpose(2,0,1)
        tile=dict(width=w,height=h,extension='EXTEND',filter='Closest',alpha=bool(alpha.min()==0),
                  rgba16=((r<<11)|(g<<6)|(b<<1)|alpha).astype('>u2').tobytes())
        validate_texture(tile);tiles.append(tile)
    for j,pts,st,mat,l in sorted(mesh(),key=lambda row:(row[0],row[3])):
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
    pics=raster([actor(True),actor()],[(i,'rest',0,d) for i in (0,1) for d in (0,-90)],402,.217,.82)
    sheet(pics,2,OUT/'fit.png',['Stadium / front','Stadium / side','Fitted / front','Fitted / side'])
