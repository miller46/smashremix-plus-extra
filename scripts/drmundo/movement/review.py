from core import *
import numpy as np,struct,subprocess
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(ROOT/'scripts/ssb64_model'))
import model_files as mf
from scripts.blitz_humanoid.animation import decode_tracks,decode_track,unpack_pose
from scripts.drmundo.native_recovery import local
from scripts.drmundo.specials.hand import key
from scripts.drmundo.air_layout import split_body
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
dest=OUT/sys.argv[1]
dest.mkdir(parents=True,exist_ok=True)
prof=read(PKG/'profile.json')
base=prof['donor']
ref=evidence(SRC)
native=roots(ref)
f=mf.load(PKG/'main.bin',PKG/'character.bin',base['main']['table_head'],base['main']['resource_head'],4)
detail=f.details['hi'];joints=detail['joints']
geo,_=mf.decode_model(f,joints,detail['mobjs'],[(j.index,j.dl) for j in joints])
tex=[];tiles={}
for k,d in geo.materials.items():
    if not d['tex_on']:tiles[k]=-1;continue
    w,h=mf.texture_dimensions(d['size'],d['wrap'])
    assert w==h==32
    tiles[k]=len(tex)
    tex.append(mf.decode_texture(f.char,d['img'],*d['tile'],w,h,d['pal']).flatten().tolist())
v={};tris=[]
weapon=set(map(key,read(PKG/'source-manifest.json')['specials']['blade']))
for tri in geo.tris:
    uv=[];cols=[];indices=[]
    for i,p,n,st,rgba in tri.corners:
        indices.append(v.setdefault((int(i),*map(int,p)),len(v)))
        uv.extend([round(float(st[j]-tri.tile_ul[j]),4) for j in range(2)])
        cols.extend(map(int,rgba[:3]))
    flag=int(tri.joint==12 and key(c[1] for c in tri.corners) in weapon)
    tris.append([*indices,tiles[tri.material],uv,cols,flag])
assert sum(t[-1] for t in tris)==104 and len(tris)==5295

def inherited(data,last):
    # The inherited tree chains through a control blob after the visible tracks.
    ptr=[4*(struct.unpack_from('>I',data,i*4)[0]&65535) for i in range(25)]
    result={}
    for i,start in enumerate(ptr):
        if not start:continue
        end=min([p for p in ptr if p>start]+[last])
        while end>start:
            try:
                result[i]=decode_track(data[start:end])
                break
            except ValueError:end-=4
        assert i in result
    return result

motion={}
for prefix,pkg in [('old',SRC),('new',PKG)]:
    meta=read(pkg/'source-manifest.json')
    bank=read(pkg/'native-bank-report.json')
    for slot in [*SLOTS,'USP_AIR','JAB_1']:
        name=CROUCH.get(slot,slot) if slot not in meta['animations'] else slot
        data=(pkg/'animations'/(name+'.bin')).read_bytes()
        if name!=slot:
            tracks=inherited(data,bank['assets'][name]['source_blob_offset'])
        elif slot in MIXED:
            tracks=split_body(slot,data,bytes.fromhex(meta['air_body_animation_hex'][slot]),ref['reference'])
        else:tracks=decode_tracks(data,26)
        n=max(r.duration for r in tracks.values())
        frames=[]
        for t in range(n+1):
            world=[]
            parent=np.eye(4)
            if slot in ('JUMP_B','AIR_JUMP_B'):
                parent=np.asarray(local(native[slot,t]['actual_root_trs']))
            for j in prof['joints']:
                i=j['index'];b=j['bind_local']
                v0=[*b['rotation_radians'],*b['translation'],*b['scale']]
                vals=unpack_pose(tracks[i].sample(t)) if i in tracks else v0
                world.append((parent if j['parent'] is None else world[j['parent']])@np.array(local(vals)))
            frames.append((np.asarray(world)[:,:3]*1.05).round(5).tolist())
        motion[prefix+slot]=frames
actor=dict(v=list(v),tris=tris,tex=tex,motion=motion)
actor['pulse']=read(PRIOR/'pulse.json')
payload=json.dumps(actor,separators=(',',':'))
(dest/'actor.json').write_text(payload)
driver=HERE.parent/'specials/draw.js'
def sheet(name,rows,angle=-85):
    w,h=180,162
    out=Image.new('RGB',(7*w,len(rows)*h),'#232138')
    d=ImageDraw.Draw(out)
    views=[]
    for i,(slot,ticks) in enumerate(rows):
        for j,t in enumerate(ticks):
            scale=.12 if slot.startswith('AIR_JUMP_B') else .144
            views.append(dict(slot=slot,t=t,angle=angle,scale=scale,center=80 if angle<-40 else 0,W=w,H=h,ground=122 if slot=='AIR_JUMP_B' else 142))
    raw=subprocess.run(['node','--v8-pool-size=1',str(driver)],input=('['+payload+','+json.dumps(views)+']').encode(),stdout=subprocess.PIPE,check=True).stdout
    step=w*h*4
    assert len(raw)==step*len(views)
    for i,vv in enumerate(views):
        x=i%7*w;y=i//7*h
        im=Image.frombytes('RGBA',(w,h),raw[i*step:i*step+step])
        d.line((x,y+142,x+w,y+142),fill='#504a6c')
        out.paste(im,(x,y),im)
        d.text((x+4,y+1),vv['slot']+'  '+str(vv['t']),fill='#cef592')
    out.save(dest/(name+'.png'))
sheet('ground',[('IDLE',[0,16,36,52,78,96,123]),('WALK_SLOW',[0,4,8,13,17,21,25]),('WALK_MEDIUM',[0,5,10,15,20,25,30]),
    ('WALK_FAST',[0,3,6,9,12,15,18]),('RUN',[0,3,5,9,11,14,17]),('RUN_BRAKE',[0,4,7,11,14,19,28])])
sheet('air',[('JUMP_F',[0,4,9,14,21,27,35]),('JUMP_B',[0,6,13,17,23,32,40]),('AIR_JUMP_F',[0,5,11,20,27,38,50]),
    ('AIR_JUMP_B',[0,6,11,16,21,26,32]),('FALL',[0,4,9,13,17,22,28]),('FALL_AERIAL',[0,4,9,13,17,22,28]),('FALL_SPECIAL',[0,4,9,13,17,22,28])])
sheet('pivot',[('DASH',[0,3,6,10,14,16,24]),('TURN',[0,2,4,6,8,10,12]),('RUN_TURN',[0,6,11,16,19,23,28]),
    ('CROUCH',[0,1,2,3,4,5,8]),('CROUCH_IDLE',[0,10,25,40,49,63,74]),('CROUCH_END',[0,1,3,4,6,8,10])])
sheet('plant',[(s,[0,2,3,4,6,9,11]) for s in ('JUMP_SQUAT','LANDING_LIGHT','LANDING_HEAVY')]+[('LANDING_SPECIAL',[0,2,4,7,11,15,22])])
sheet('front',[(s,[0,3,6,9,12,15,18]) for s in ('RUN','WALK_FAST','RUN_TURN','FALL','FALL_SPECIAL')],-6)
print('Decoded',len(motion),'clip versions')
