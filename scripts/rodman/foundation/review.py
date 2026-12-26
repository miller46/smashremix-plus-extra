"""Compare packed avatars, raster a 32x32 select portrait and review both facings."""
import base64,json,os,re,struct,sys,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/ssb64_model')]
from scripts.blitz_humanoid.animation import decode_tracks,unpack_pose
import model_files as MF

D=ROOT/'artifacts/rodman/foundation'
OLD=ROOT/'extra_characters/Rodman'
RASTER=Path(__file__).with_name('raster.js')
def read(p):return json.loads(p.read_bytes())
def encoded(b):return base64.b64encode(b).decode()
def floats(a):return encoded(np.asarray(a,dtype='<f4').tobytes())

def avatar(pkg,held=False,profile_path=None,*,bodies=None,head=None):
    profile=read(profile_path or pkg/'profile.json')
    fighter=MF.load(pkg/'main.bin',pkg/'character.bin',main_int_head=profile['donor']['main']['table_head'],
        main_ext_head=profile['donor']['main']['resource_head'],char_int_head=profile['donor']['character']['table_head'])
    hi=fighter.details['hi']
    addr=int(re.search(r'HELD_BALL_DISPLAY\((\d+)\)',(pkg/'moves_data.asm').read_text())[1])
    g,_=MF.decode_model(fighter,hi['joints'],hi['mobjs'],[(j.index,addr if held and j.index==12 else
                       head if head is not None and j.index==8 else j.dl) for j in hi['joints']])
    atlas=[dict(w=1,h=1,rgb=encoded(bytes([255]*3)))]
    tex={}
    for k,d in g.materials.items():
        if not d['tex_on']:
            tex[k]=0
            continue
        w,h=MF.texture_dimensions(d['size'],d['wrap'])
        fmt,bits=d['tile']
        im=MF.decode_texture(fighter.char,d['img'],fmt,bits,w,h,d['pal'])
        tex[k]=len(atlas)
        atlas.append(dict(w=w,h=h,rgb=encoded(np.asarray(im,dtype='u1')[:,:,:3].tobytes())))
    corners=[];verts=[];ids={};indices=[]
    for tri in g.tris:
        indices.append(tex[tri.material])
        for c in tri.corners:
            key=(c[0],*c[1])
            if key not in ids:
                ids[key]=len(verts)
                verts.append(key)
            corners.extend([ids[key],c[3][0]-tri.tile_ul[0],c[3][1]-tri.tile_ul[1],*c[4][:3]])
    scale=struct.unpack_from('>f',(pkg/'main.bin').read_bytes(),profile['engine']['attribute_offset'])[0]
    mesh=dict(verts=floats(verts),corners=floats(corners),atlas=atlas,material=encoded(bytes(indices)),scale=scale)
    clips={};checks={}
    for file in sorted((pkg/'animations').glob('*.bin')):
        k=file.stem
        if held and not k.startswith(('PASS','DUNK','BOXOUT')):continue
        path=bodies/file.name if bodies and (bodies/file.name).exists() else file
        tr=decode_tracks(path.read_bytes(),26)
        n=tr[0].duration
        assert len(tr)==26 and all(x.duration==n for x in tr.values())
        matrices=[]
        for t in range(n+1):
            world=[]
            for i,j in enumerate(profile['joints']):
                a=unpack_pose(tr[i].sample(t))
                m=np.eye(4)
                m[:3,:3]=MF.rot_zyx(*a[:3])@np.diag(a[6:])
                m[:3,3]=a[3:6]
                world.append(m if j['parent'] is None else world[j['parent']]@m)
            matrices.append(world[:25])
        frames=np.array(matrices)[:,:,:3,:]
        assert np.isfinite(frames).all()
        clips[k]=dict(n=n+1,world=floats(frames),loop=tr[0].loop)
        v=np.asarray(verts)
        soles=[]
        for j in (19,24):
            points=v[v[:,0]==j,1:]
            heights=(frames[:,j,1,:3]@points.T+frames[:,j,1,3:4])*scale
            soles.append(heights.min(axis=1))
        ground=np.minimum(*soles)
        xyz=frames[:,:,:,3]*scale
        jump=np.linalg.norm(np.diff(xyz,axis=0),axis=-1)
        checks[k]=dict(duration=n,loop=tr[0].loop,ground=[float(ground.min()),float(ground.max())],
                       max_step=float(jump.max()),worst_tick=int(np.unravel_index(jump.argmax(),jump.shape)[0]))
    return dict(mesh=mesh,clips=clips),checks

def render(actors,shots,w=282,h=320,scale=.43,ground=None,**kw):
    meta=dict(actors=actors,width=w,height=h,scale=scale,ground=h-18 if ground is None else ground,**kw)
    raw=subprocess.check_output(['node',str(RASTER)],input=(json.dumps(meta)+'\n'+json.dumps(shots)).encode())
    size=4*w*h
    assert len(raw)==size*len(shots)
    return [Image.frombytes('RGBA',(w,h),raw[i:i+size]).convert('RGB') for i in range(0,len(raw),size)]

def board(out,actors,shots,n=4,w=280,h=315,scale=.425):
    sheet=Image.new('RGB',(n*w,((len(shots)+n-1)//n)*h),(17,23,32))
    draw=ImageDraw.Draw(sheet)
    for i,(im,shot) in enumerate(zip(render(actors,shots,w,h,scale),shots)):
        x,y=i%n*w,i//n*h
        sheet.paste(im,(x,y))
        a,k,t,ang=shot
        base='P3' if (out.parent/'Rodman/rebound.asm').exists() else 'R48'
        draw.text((x+8,y+5),f'{base if a%2==0 else out.parent.name}    {k}   {t}    {ang}°',fill='#ceefbc')
    sheet.save(out)

def portrait(a,out,pkg):
    # Project the fitted head directly into a square with room for the shoulder line.
    im=render([a],[[0,'MENU_WAIT',0,8]],256,256,1.36,ground=929)[0]
    im.save(out/'face.png')
    portrait_file=pkg/'portrait.png'
    thumb=im.resize((32,32),Image.Resampling.LANCZOS)
    if portrait_file.exists():
        with Image.open(portrait_file) as saved:
            assert saved.convert('RGB').tobytes()==thumb.tobytes(), 'Portrait differs from this model'
    else:
        thumb.save(portrait_file)

def run(out):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    pkg=out/'Rodman'
    actors=[]
    ball=(pkg/'rebound.asm').exists()
    control=ROOT/'extra_characters/_RodmanFoundation/Rodman' if ball else OLD
    for held in [False,True]:
        for package in (control,pkg):
            actor,checks=avatar(package,held)
            actors.append(actor)
            if not held and package==pkg:
                (out/'motion.json').write_text(json.dumps(checks,indent=2)+'\n')
                for name,r in checks.items():
                    if name in ('IDLE','CROUCH','TURN','WALK_SLOW','MENU_WAIT'):
                        print(name,r)
    board(out/'stance.png',actors,[(i,'IDLE',0,angle) for i in (0,1) for angle in (0,-40,-90,90)])
    board(out/'defense.png',actors,[(1,k,t,angle) for k,t in [('MENU_WAIT',0),('MENU_SELECTED',20),('CROUCH_IDLE',9),('TURN',5)] for angle in (0,-54,-90)])
    board(out/'stride.png',actors,[(1,k,t,-78) for k,step in [('WALK_FAST',3),('WALK_SLOW',5)] for t in range(0,8*step,step)],4,205,248,.33)
    board(out/'contact.png',actors,[(i,k,t,ang) for k,t in [('PASS_GROUND',10),('DUNK_GROUND',14),('BOXOUT_GROUND',12)] for i in (2,3) for ang in (-36,-90)],4,232,302,.31)
    if ball:
        shots(out,actors)
    portrait(actors[1],out,pkg)
    data=dict(actors=actors,width=400,height=366,scale=.478,ground=334)
    (out/'actors.json').write_text(json.dumps(data,separators=(',',':')))
    if (pkg/'foundation.json').exists():
        assert len(base64.b64decode(actors[3]['mesh']['material']))==read(pkg/'foundation.json')['triangles']
def shots(out,actors):
    for move,ticks,release in [('DUNK',[2,5,7,10,13,16,17,18,19,20,21,23,26,31,38,42],20),
                               ('PASS',[2,4,6,8,10,11,12,13,16,20,26,34],12)]:
        for state,angle in [('GROUND',-86),('AIR',-34)]:
            k=move+'_'+state
            board(out/(k+'.png'),actors,[(3 if t<release else 1,k,t,angle) for t in ticks],4,223,247,.274)
    board(out/'release.png',actors,[(i+(2 if t<r else 0),k,t,-62)
        for k,ticks,r in [('PASS_GROUND',(6,10,11,13),12),('DUNK_GROUND',(15,17,19,21),20)]
        for i in (0,1) for t in ticks],4,228,262,.288)

if __name__=='__main__':run(D/sys.argv[1])
