"""Kamek's DS mesh in native model units. Original UVs, rigid sleeves and shoes."""
import sys, json, os, hashlib, struct
from pathlib import Path
import numpy as np
from math import sin, cos, pi
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
OUT=ROOT/'artifacts/kamek'
SRC=OUT/'source'
PKG=ROOT/'extra_characters/Kamek'
ABI=ROOT/'extra_characters/DrMundo'
ROM=ROOT/'smashremix/roms/original.z64'
S=36.
xyz=np.array([(0,6,0),(0,4,0),(0,6,0),(2.7,7.55,1),(2.7,7.55,1),(3.7,6.9,2.6),(4.37,6.7,4.25),
 (0,8.3,.25),(0,9.4,.6),(-3.22,8.35,0),(-3.22,8.35,0),(-5.1,9.2,.65),(-7.16,10.23,1.26),
 (-7.16,10.23,1.26),(0,3,0),(2,3.8,0),(2,3.8,0),(2,2.6,0),(2,1.1,0),(2,1.1,0),
 (-2,3.8,0),(-2,3.8,0),(-2,2.6,0),(-2,1.1,0),(-2,1.1,0),(0,0,0)])*S
tip=np.array([-5.3,15.75,3.6])*S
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
def fit_shoes(j,points):
    # The stock hem hides the heel and cuts across the top of the boot.
    # Keep its original UV islands, ease the cap inward and flatten the tread.
    v=points.copy()
    if j in (19,24):
        x,y,z=v.T
        ankle=xyz[j]
        upper=np.clip((y-48)/30,0,1)
        x[:]=ankle[0]+(x-ankle[0])*(.88-.26*upper)
        z[:]=10+(z-10)*(1.0-.48*upper)
        y[:]=np.where(y<8,0,y*.83)
    if j==2:
        x,y,z=v.T
        hem=np.clip((165-y)/95,0,1)
        x*=1+.057*hem
        y+=np.clip((105-z)/210,0,1)*hem*26
        z*=1+.075*hem
    return v

def mesh(fit=True):
    # Resolve duplicate OBJ seam vertices before assigning rigid components.
    lines=(SRC/'kamek.obj').read_text().splitlines()
    v=np.array([s.split()[1:] for s in lines if s.startswith('v ')],float)
    uv=np.array([s.split()[1:] for s in lines if s.startswith('vt ')],float)
    faces=[];groups={}
    for s in lines:
        if s.startswith('usemtl '):glass=s.endswith('glass')
        if not s.startswith('f '):continue
        ids,tex=np.array([[int(i)-1 for i in t.split('/')[:2]] for t in s.split()[1:]]).T
        keys=list(map(tuple,v[ids].round(3)))
        group=set(keys).union(*(groups[k] for k in keys if k in groups))
        for k in group:groups[k]=group
        faces.append((ids,uv[tex],glass))
    components={}
    for i,k in enumerate(map(tuple,v.round(3))):
        if k in groups:components.setdefault(id(groups[k]),i)
    for ids,st,glass in faces:
        pts=v[ids];x,y,z=pts.mean(0)
        i=components[id(groups[tuple(pts[0].round(3))])]
        j={0:6,90:24,180:19,270:12,2493:12,2571:12}.get(i,8)
        if i==882:
            j=2
            if x < -3.85 and y>6.5:j=10
            if x > 2.85 and z>1.65 and y>4.15:j=4
        if i==2454:continue
        normal=np.cross(pts[1]-pts[0],pts[2]-pts[0])
        if np.linalg.norm(normal)<1e-6:continue
        # Console mirror wrapping for both cheeks, the instep and sole.
        st=1-abs(st%2-1)
        st[:,1]=1-st[:,1]
        shade=int(np.clip(225+np.dot(normal/np.linalg.norm(normal),[-13,30,18]),175,255))
        yield j,fit_shoes(j,pts*S) if fit else pts*S,st,int(glass),shade
    # Fill the two shoulder cavities behind the moving sleeves. No extra limbs.
    for center,rad in [((0,7.5,0),(3.65,2.2,2.45)),((-3.9,8.45,.18),(1.85,1.62,1.5)),((3.12,7.1,1.8),(1.46,1.58,1.66))]:
        def point(a,b):return (np.array(center)+np.array(rad)*[cos(a)*sin(b),cos(b),sin(a)*sin(b)])*S
        for k in range(8):
            for m in range(4):
                a=k*pi/4;b=m*pi/4;d=pi/4
                q=[point(a,b),point(a+d,b),point(a+d,b+d),point(a,b+d)]
                for idx in ((0,1,2),(0,2,3)):
                    if (m==0 and idx[1]==1) or (m==3 and idx[1]==2):continue
                    yield 2,np.array([q[t] for t in idx]),np.tile([.35,.82],(3,1)),0,235-12*m

def textures():
    from PIL import Image
    return [np.asarray(Image.open(SRC/f'kamek_{k}.png').convert('RGB')) for k in ('body','glass')]

def pack(geo,p=profile):
    from scripts.blitz_humanoid.profile import read_donor
    from scripts.blitz_humanoid.model import build_model
    from scripts.blitz_humanoid.textures import validate_texture
    images=textures()
    tiles={};tris=[];fallback=0
    for j,pts,st,mat,shade in geo:
        pos=np.rint((pts-xyz[j])@R[j]).astype(int)
        if not np.cross(pos[1]-pos[0],pos[2]-pos[0]).any():continue
        im=images[mat];h,w=im.shape[:2]
        tex=st*[w,h]
        # 4 KiB TMEM. Reuse overlapping strips for triangles crossing atlas seams.
        candidates=[(0,0,32,32)] if mat else [(x,y,32,64) for x in (0,32,16) for y in (0,64,32)]+[(0,y,64,32) for y in range(0,97,16)]
        for x,y,a,b in candidates:
            if (tex.min(0)>=[x,y]).all() and (tex.max(0)<=[x+a,y+b]).all():break
        else:
            # A long thin UV island can span more than one full TMEM strip.
            fallback+=1
            x,y,a,b=0,0,32,64
            mat=2
        key=(mat,x,y)
        if key not in tiles:
            pix=im[y:y+b,x:x+a] if mat!=2 else im[::2,::2]
            r,g,blue=(pix.astype(np.uint16)>>3).transpose(2,0,1)
            t=dict(width=a,height=b,extension='EXTEND',filter='Closest',alpha=False,
                   rgba16=((r<<11)|(g<<6)|(blue<<1)|1).astype('>u2').tobytes())
            validate_texture(t);tiles[key]=t
        uv=st.copy() if mat==2 else (tex-[x,y])/[a,b]
        uv[:,1]=1-uv[:,1]
        tris.append(dict(joint=j,vertices=pos.tolist(),texture=tiles[key],uv=uv.tolist(),color=(shade,shade,shade,255)))
    _,main,base=read_donor(ROM)
    print(len(tiles),'texture tiles,',fallback,'long faces')
    return build_model(p,main,base,tris)

if __name__=='__main__':
    lease()
    PKG.mkdir(exist_ok=True); (PKG/'animations').mkdir(exist_ok=True)
    write(PKG/'profile.json',profile)
    from scripts.blitz_humanoid.profile import read_donor
    _,dm,dc=read_donor(ROM)
    (OUT/'main.bin').write_bytes(dm); (OUT/'character.bin').write_bytes(dc)
    main,raw,info=pack(mesh())
    print(len(main),len(raw),info['triangles'],info['joints_with_geometry'])
    (OUT/'base.bin').write_bytes(main); (PKG/'character.bin').write_bytes(raw)
    write(OUT/'model.json',info)
