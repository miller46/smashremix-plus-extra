"""Match-scale offline comparison of unpacked ROM inputs, including both facings."""
from build import *
import struct,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(ROOT/'scripts/ssb64_model'))
import model_files as mf
from scripts.blitz_humanoid.animation import decode_tracks,unpack_pose
from scripts.blitz_humanoid.profile import target
from scripts.drmundo.native_recovery import local,triangles
from hand import key
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
auth=json.loads((OUT/'author.json').read_bytes())
prof=json.loads((PKG/'profile.json').read_bytes())
base=prof['donor']
dest=OUT/sys.argv[1]
dest.mkdir(exist_ok=True)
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
weapon=set(map(key,auth['blade']))
for tri in geo.tris:
    uv=[];cols=[];indices=[]
    for i,p,n,st,rgba in tri.corners:
        indices.append(v.setdefault((int(i),*map(int,p)),len(v)))
        uv.extend([round(float(st[j]-tri.tile_ul[j]),4) for j in range(2)])
        cols.extend(map(int,rgba[:3]))
    flag=int(tri.joint==12 and key(c[1] for c in tri.corners) in weapon)
    tris.append([*indices,tiles[tri.material],uv,cols,flag])
assert sum(t[-1] for t in tris)==104 and len(tris)==5295
blade=(PKG/'bonesaw.bin').read_bytes()
blade=[[[p for p,c in tri],[x for p,c in tri for x in c[:3]]] for tri in triangles(blade,target(blade,0),0)]
assert len(blade)==86
motion={}
for slot,desc in auth['slots'].items():
    for prefix,folder in [('new',PKG),('old',SOURCE)]:
        data=(folder/'animations'/(slot+'.bin')).read_bytes()
        tracks=decode_tracks(data,26)
        frames=[]
        for t in range((180 if prefix=='old' and slot.startswith('DOSAGE') else desc['duration'])+1):
            world=[]
            for j in prof['joints']:
                m=np.array(local(unpack_pose(tracks[j['index']].sample(t))))
                world.append(m if j['parent'] is None else world[j['parent']]@m)
            frames.append((np.asarray(world)[:,:3]*1.05).round(5).tolist())
        motion[prefix+slot]=frames
center=struct.unpack('>fff',bytes.fromhex('c13dd8a3c31709dbc286b652'))
actor=dict(v=list(v),tris=tris,tex=tex,blade=blade,motion=motion,center=center)
if auth['stage']>=2:actor['fire']=json.loads((OUT/'fire.json').read_bytes())
if (OUT/'pulse.json').exists():actor['pulse']=json.loads((OUT/'pulse.json').read_bytes())
def render(views):
    raw=subprocess.run(['node','--v8-pool-size=1',str(HERE/'draw.js')],input=json.dumps([actor,views],separators=(',',':')).encode(),stdout=subprocess.PIPE,check=True).stdout
    off=0
    for view in views:
        w,h=view['W'],view['H']
        im=Image.frombytes('RGBA',(w,h),raw[off:off+w*h*4]);off+=w*h*4
        yield im
    assert off==len(raw)
def make(name,items,angles):
    w,h=272,236
    views=[]
    for slot,ticks in items:
        for i,a in enumerate(angles):
            for t in ticks:
                center=265 if slot.startswith('BONESAW') else 0
                if a>0:center=-center
                views.append(dict(slot=slot,t=t,base=i==0,W=w,H=h,angle=a,center=center,scale=.185 if slot.startswith('BONESAW') else .206,ground=h-24))
    sheet=Image.new('RGB',(w*len(ticks),h*len(items)*len(angles)),'#192334')
    pen=ImageDraw.Draw(sheet)
    font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',13)
    for i,(img,r) in enumerate(zip(render(views),views)):
        x=i%len(ticks)*w;y=i//len(ticks)*h
        pen.line((x+4,y+h-24,x+w-4,y+h-24),fill='#495773')
        sheet.paste(img,(x,y),img)
        label='R43' if r['base'] else sys.argv[1]
        pen.text((x+8,y+5),f"{label}   {r['slot'].replace('_',' ')}    {r['t']}",font=font,fill='#8fb8de' if r['base'] else '#ffcb7e')
    sheet.save(dest/(name+'.png'))
make('cleaver',[(s,[0,9,13,14,18,25]) for s in ('BONESAW_GROUND','BONESAW_AIR')],[-84,-84,86])
if auth['stage']>=2:make('burn',[(s,[0,5,7,11,17,22]) for s in ('DOSAGE_GROUND','DOSAGE_AIR')],[-82,-82,86])
if auth['stage']>=3:
    make('rise',[(s,[0,5,8,14,23,40]) for s in ('USP_GROUND','USP_AIR')],[-84,-84,86])
    make('fall',[('FALL_SPECIAL',[0,6,12,18,24]),('LANDING_SPECIAL',[0,4,9,14,22])],[-84,-84])
(dest/'actor.json').write_text(json.dumps(actor,separators=(',',':')))
print('Rendered packed geometry',len(tris),'faces,',len(weapon),'held,',len(blade),'thrown.')
