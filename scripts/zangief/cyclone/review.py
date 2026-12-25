"""Inspect packed Zangief draws and motion at native scale."""
import sys,json,os,hashlib,subprocess,struct,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human')]
from scripts.base_human.review import *  # Base Human software raster and motion decoder
from PIL import ImageDraw,ImageFont
from scripts.zangief.obj_source import read_obj
D=ROOT/'artifacts/zangief/cyclone'
S=ROOT/'artifacts/zangief/source'
def stamp(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def geometry(pkg=None):
    verts=[]; corners=[]; ids={}; mat=[]
    atlas=[dict(w=1,h=1,rgb=encode(bytes([255]*3)))]
    def tri(j,tex,rows):
        mat.append(tex)
        for p,u,v,c in rows:
            k=(j,*p)
            if k not in ids:ids[k]=len(verts);verts.append(k)
            corners.extend((ids[k],u,v,*c))
    if pkg is None:
        lock=read(ROOT/'scripts/zangief/source-lock.json')
        for name,r in lock['files'].items():
            if name.endswith(('.obj','.bmp','.mtl')):assert stamp(S/name)==r['sha256']
        src=next(S.rglob('ZANGIEF.obj'))
        o=read_obj(src)
        mats=sorted(set(f['material'] for f in o['faces']))
        for m in mats:
            im=Image.open(src.parent/('t'+m[4:8]+'_0.bmp')).convert('RGB')
            atlas.append(dict(w=im.width,h=im.height,rgb=encode(im.tobytes())))
        for f in o['faces']:
            q=[]
            for vi,ui in f['corners']:
                x,y,z=o['vertices'][vi];u,v=o['uvs'][ui]
                q.append(((x*390,(y+1.15228)*390,z*390),512*u,512*(2-v),(255,255,255)))
            tri(0,mats.index(f['material'])+1,q)
    else:
        raw=(pkg/'character.bin').read_bytes();report=read(pkg/'export-manifest.json')['model']
        by={}
        for tex in report['textures']:
            o=tex['offset'];by[o]=len(atlas)
            a=np.frombuffer(raw,dtype='>u2',count=tex['bytes']//2,offset=o)
            rgb=np.stack([((a>>i)&31)*255//31 for i in (11,6,1)],axis=1).astype('u1')
            atlas.append(dict(w=tex['width'],h=tex['height'],rgb=encode(rgb.tobytes())))
        def parse(j,start,depth=0):
            assert depth<6
            t=0;cache={}
            for k in range(start,len(raw)-7,8):
                a,b=struct.unpack_from('>II',raw,k);op=a>>24;ptr=(b&65535)*4
                if op==253:t=by[ptr]
                if op==215 and not b:t=0
                if op==222:
                    parse(j,ptr,depth+1)
                    if (a>>16)&255:return
                if op==223:return
                if op==1:
                    n=a>>12&255
                    for i in range(n):
                        w=struct.unpack_from('>hhhHhhBBBB',raw,ptr+i*16)
                        cache[(a>>1&127)-n+i]=(w[:3],w[4]/32,w[5]/32,w[6:9])
                if op in (5,6):
                    for word in ([a,b] if op==6 else [a]):
                        tri(j,t,[cache[((word>>i)&255)//2] for i in (16,8,0)])
            raise ValueError(start)
        for j,start in report['display_offsets'].items():parse(int(j),start)
        assert len(mat)==report['triangles'],(len(mat),report['triangles'])
    return dict(verts=floats(verts),corners=floats(corners),material=encode(bytes(mat)),atlas=atlas,scale=1)
def frames(pkg,key):
    from scripts.blitz_humanoid.animation import decode_tracks,serialize_tracks
    data=(pkg/'animations'/(key+'.bin')).read_bytes()
    if key in MIXED:
        offsets=[int.from_bytes(data[i:i+4],'big')%65536*4 for i in range(0,104,4)]
        assert offsets[0]==104
        data=serialize_tracks({j:data[a:b] for j,(a,b) in enumerate(zip(offsets[1:],offsets[2:]+[len(data)])) if a},26)
    tr=decode_tracks(data,26)
    if key in MIXED:tr[25]=tr[0]
    n=int(next(iter(tr.values())).duration)
    fr=np.asarray([worlds(tr,t,PROFILE)[:25] for t in range(n+1)])
    return with_parent(key,fr)[:,:,:3,:]
def actor(pkg,keys):
    clips={}
    for k in keys:
        v=frames(pkg,k) if k else np.tile(np.eye(4)[:3],(1,25,1,1))
        clips[k]=dict(n=len(v),world=floats(v))
    return dict(mesh=geometry(pkg),clips=clips)
def render(actors,shots,w=320,h=300,scale=.3):
    meta=dict(actors=actors,width=w,height=h,scale=scale,ground=h-21)
    data=subprocess.check_output(['node',str(RASTER)],input=(json.dumps(meta)+'\n'+json.dumps(shots)).encode())
    return [Image.frombytes('RGBA',(w,h),data[i:i+4*w*h]).convert('RGB') for i in range(0,len(data),4*w*h)]
def board(path,ims,n):
    w,h=ims[0].size
    im=Image.new('RGB',(n*w,math.ceil(len(ims)/n)*h))
    for i,p in enumerate(ims):im.paste(p,(i%n*w,i//n*h))
    im.save(path)
if __name__=='__main__':
    assert os.getenv('BLITZ_HEAVY_LOCK_HELD')=='1'
    if sys.argv[1]=='source':
        board(D/'source.png',render([actor(None,[''])],[[0,'',0,a] for a in (180,90)],440,340,.36),2)
        board(D/'old.png',render([actor(D/'old',['IDLE','SPD_HOLD'])],[[0,k,t,a] for k,t in [('IDLE',0),('SPD_HOLD',14)] for a in (0,-90)]),2)
    else:
        out=D/sys.argv[1]
        groups=[
         'IDLE:0,22,65 WALK_FAST:0,6,12 RUN:0,5,10 RUN_TURN:3,8,13',
         'SPD_START:6 SPD_HOLD:0,4,9,12,15,18,21,24,29,34 SPD_RECOVERY:10',
         'GRAB:6 GRAB_PULL:6 THROW_F:6,11,16,20 THROW_B:5,10,14,18,21,30',
         'LARIAT_GROUND:4,8,11,14,17,20,23,30,36 SKY_GROUND:6,14,32',
         'JUMP_SQUAT:4 JUMP_F:5,13 AIR_JUMP_B:3,10,17 FALL:6 FALL_AERIAL:12 FALL_SPECIAL:8 LANDING_LIGHT:3 LANDING_SPECIAL:4,9',
         'JAB_1:4 JAB_2:7 FTILT:11 UTILt:9 DTILT:5,11,15 DASH_ATTACK:11 FSMASH:16 USMASH:13 DSMASH:12,24',
         'NAIR:10,18 FAIR:5,11,18,26 BAIR:9 UAIR:7 DAIR:9,15 LANDING_FAIR:3 LANDING_DAIR:4',
         'ENTRY_START:4 ENTRY_END:8 TAUNT:9,24,42,65 MENU_SELECTED:8,36 MENU_VICTORY_1:32 MENU_VICTORY_2:78 MENU_WAIT:32 MENU_LOSE:22']
        for arg in sys.argv[2:]:
            line=groups[int(arg)].upper() if arg.isdigit() else arg
            shots=[]
            for a in line.split():
                k,l=a.split(':')
                for i in l.split(','):shots.append([0,k,int(i),-16 if k.startswith('MENU_') else -90])
            act=actor(out/'Zangief',dict.fromkeys(v[1] for v in shots))
            for shot in shots:shot[2]=min(shot[2],act['clips'][shot[1]]['n']-1)
            pics=render([act],shots,236,227,.24)
            for p,(_,k,t,_) in zip(pics,shots):ImageDraw.Draw(p).text((4,4),k+' '+str(t),fill='#9abacf')
            board(out/((arg if arg.isdigit() else 'shot')+'.png'),pics,4)
