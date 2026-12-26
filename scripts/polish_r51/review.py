"""Project actual display lists and animation samples with the same camera."""
import base64,struct,subprocess,json
import numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
from scripts.scorpion.source_contract import display_triangles
from scripts.humanoid.animation import decode_tracks
from scripts.contact_r49.pose import world
R=Path(__file__).resolve().parents[1]/'ninja_rebuild/raster.js'


def encode(a):
    return base64.b64encode(a).decode()


def floats(a):
    return encode(np.array(a,dtype='<f4').tobytes())


def mesh(d):
    verts,ids,indices,tex=[],{},[],[]
    atlas=[dict(w=1,h=1,rgb=encode(b'\xff'*3))]
    for j in range(25):
        off=struct.unpack_from('>H',d,15328+44*j+6)[0]*4
        if not off: continue
        tris=display_triangles(d,off)
        which=0
        at=off
        before=len(tex)
        while True:
            a,b=struct.unpack_from('>II',d,at)
            op=a>>24
            if op==0xdf:break
            if op==0xfd:
                offset=(b&65535)*4
            elif op==0xf2:
                w,h=((b>>12)&4095)//4+1,(b&4095)//4+1
                assert w*h<=4096
                px=np.frombuffer(d,dtype='>u2',offset=offset,count=w*h)
                rgb=np.stack([((px>>k)&31)*255//31 for k in (11,6,1)],axis=1).astype('u1')
                which=len(atlas)
                atlas.append(dict(w=w,h=h,rgb=encode(rgb.tobytes())))
            elif op in (5,6):
                tex.extend([which]*(op-4))
            elif op==0xd7 and not b:
                which=0
            at+=8
        assert len(tex)-before==len(tris)
        for tri in tris:
            for v in tri:
                key=(j,*v[:3])
                if key not in ids:
                    ids[key]=len(verts)
                    verts.append(key)
                indices.extend((ids[key],v[4]/32,v[5]/32,*v[6:9]))
    return dict(verts=floats(verts),corners=floats(indices),material=encode(bytes(tex)),atlas=atlas,scale=1),np.array(verts)


def pose(v,t):
    return [x[:3] for x in list(world(v,t).values())[:25]]


def render(E,D):
    for n,slots in [('Boris',('SELECTED',)),('Stout',('LANDING_BAIR','THROW_B')),
                    ('Core',('THROW_B',)),('Tall',('THROW_B',))]:
        model,cloud=mesh((E/n/'character.bin').read_bytes())
        clips={}
        for s in slots:
            p=Path(n)/'animations'/(s+'.bin')
            for key,path in [('R50',D/'baseline'/p),('R51',E/p)]:
                if not path.exists():continue
                v=decode_tracks(path.read_bytes(),26)
                frames=np.array([pose(v,t) for t in range(v[0].duration+1)])
                clips[key+s]=dict(n=len(frames),world=floats(frames))
            meta=dict(width=172,height=234,ground=224,scale=.278,actors=[dict(mesh=model,clips=clips)])
            ticks={'SELECTED':[0,6,12,18,25,33,38,44,52],'LANDING_BAIR':[0,2,4,6,8,10,12,14],
                   'THROW_B':[0,6,10,14,18,22,27,33,40]}[s]
            rows=[(k,a) for a in ([0,75] if n=='Boris' else [0,90,-90]) for k in clips if k.endswith(s)]
            calls=[(0,k,t,a) for k,a in rows for t in ticks]
            data=json.dumps(meta)+'\n'+json.dumps(calls)
            raw=subprocess.check_output(['node',str(R)],input=data.encode())
            w,h=meta['width'],meta['height']
            sheet=Image.new('RGB',(len(ticks)*w,len(rows)*(h+18)),(17,24,33))
            canvas=ImageDraw.Draw(sheet)
            for i,(_,key,t,a) in enumerate(calls):
                j=i*w*h*4
                u,v=w*(i%len(ticks)),(h+18)*(i//len(ticks))
                sheet.paste(Image.frombytes('RGBA',(w,h),raw[j:j+w*h*4]),(u,v+18))
                canvas.text((u+5,v+2),f'{key[:3]} {n}   {a} deg   {t}',fill='white')
            sheet.save(D/(n+'-'+s+'.png'))
            print(n,s,flush=True)
        if n=='Boris':
            meta.update(width=420,height=470,ground=438,scale=.54)
            player="""<meta charset=utf-8><title>Boris · R50 and R51</title>
<style>body{background:#101923;color:white;font:17px system-ui;text-align:center}button,input{margin:15px;vertical-align:middle}canvas{max-width:46%}</style>
<h2>Boris &nbsp; · &nbsp; R50 left &nbsp; / &nbsp; R51 right</h2>
<p>60 Hz selection preview from the exported model and motion. Drag to step through the gesture.</p>
<canvas width=420 height=470></canvas> <canvas width=420 height=470></canvas><br>
<button onclick="running=!running">Play / pause</button>Frame <input id=t type=range min=0 max=52 oninput="running=false"><output id=f></output>
View <input id=a type=range min=-180 max=180 value=0><script>"""+R.read_text()+"""
const p=study("""+json.dumps(meta)+"""),panels=[...document.querySelectorAll('canvas')];let running=true;
function frame(ms){if(running)t.value=Math.min(52,Math.floor(ms*.06)%85);f.value=t.value;
panels.forEach((el,i)=>{const c=el.getContext('2d'),px=c.createImageData(420,470);
p(0,(i?'R51':'R50')+'SELECTED',+t.value,+a.value,px.data);c.putImageData(px,0,0)});requestAnimationFrame(frame)}
requestAnimationFrame(frame)</script>"""
            (D/'Boris.html').write_text(player,encoding='utf8')



def reactions(E,D):
    import sys
    sys.path.insert(0,str(R.parents[1]/'ssb64_model'))
    import model_files as mf,figatree as ft,jointanim as ja
    from moves import reactions as edits
    p=E/'DrMundo'
    f=mf.load(p/'main.bin',p/'character.bin',0x164,0,4)
    model,cloud=mesh((p/'character.bin').read_bytes())
    clips={}
    calls=[]
    for k,_,_ in edits():
        flags={0x622:0xa0000000,0x623:0xa0000000,0x624:0x40000000,0x625:0x40000000,0x62a:0x80000000}.get(k,0)
        for base,tag in ((D/'baseline','R50'),(E,'R51')):
            d=(base/f'DrMundo/animations/NATIVE_{k:04X}.bin').read_bytes()
            track=ft.load(f,d,flags=flags)
            mats=[]
            for t in range(track['frames']):
                w=[]
                for j in f.details['hi']['joints'][:25]:
                    row=track['values'].get(f'joint_{j.index:02d}')
                    m=ja.matrix({c:x[t] for c,x in row.items()} if row else ja.rest_values(j))
                    w.append(w[j.parent]@m if j.parent is not None else m)
                mats.append(np.array(w)[:,:3])
            key=f'{tag} {k:04X}'
            clips[key]=dict(n=len(mats),world=floats(mats))
            calls.extend((0,key,int(t),-64) for t in np.linspace(0,len(mats)-1,6).round())
    w,h=185,184
    meta=dict(width=w,height=h,ground=h-28,scale=.185,actors=[dict(mesh=model,clips=clips)])
    for page,i in enumerate(range(0,len(calls),48)):
        items=calls[i:i+48]
        data=json.dumps(meta)+'\n'+json.dumps(items)
        raw=subprocess.check_output(['node',str(R)],input=data.encode())
        sheet=Image.new('RGB',(6*w,(len(items)//6)*(h+16)),(17,24,33))
        draw=ImageDraw.Draw(sheet)
        for j,(_,key,t,ang) in enumerate(items):
            u,v=j%6*w,j//6*(h+16)
            draw.text((u+5,v),key+'    '+str(t),fill='#fbba66' if 'R51' in key else 'white')
            sheet.paste(Image.frombytes('RGBA',(w,h),raw[j*w*h*4:(j+1)*w*h*4]),(u,v+16))
        sheet.save(D/f'Mundo-{page}.png')



def gengar_mesh(d, tongue=False):
    """Decode the visible joints and the CI4 / CI8 materials once per review."""
    from scripts.gengar_runtime_layout import DESCRIPTOR_OFFSET
    from scripts.gengar_punch_proposals import target
    # Only 13 body joints carry visible geometry. Pack the active matrices
    # into the existing 25-slot rasterizer in that same order.
    joints=[1,3,4,5,11,12,13,19,20,21,25,26,27]
    if tongue:
        joints.append(15)
    verts,indices,materials=[],[],[]
    atlas=[]
    for j,bone in enumerate(joints):
        off=target(d,target(d,DESCRIPTOR_OFFSET+44*bone+4)+4)
        if bone==15:
            # The default hidden list starts with END. The move shows the surface only.
            assert d[off:off+8]==bytes.fromhex('df00000000000000')
            off+=8
        end=d.index(bytes.fromhex('df00000000000000'),off)
        tris=display_triangles(d,off)
        entries=[]
        for at in range(off,end,8):
            a,b=struct.unpack_from('>II',d,at)
            if a>>16 in (0xf540,0xf548):
                eight=(a>>16)==0xf548
            elif a>>16==0xfd10:
                lut=4*(b&65535)
            elif a>>24==0xf0:
                colors=1+((b>>14)&1023)
            elif a>>24==0xf2:
                w,h=((b>>12)&4095)//4+1,(b&4095)//4+1
            elif a>>16==0xfd50:
                start=4*(b&65535)
                raw=np.frombuffer(d,dtype='u1',offset=start,count=w*h if eight else w*h//2)
                indexed=raw if eight else np.stack([raw>>4,raw&15],axis=1).reshape(-1)
                palette=np.frombuffer(d,dtype='>u2',offset=lut,count=colors)
                rgb=np.stack([((palette>>k)&31)*255//31 for k in (11,6,1)],axis=1).astype('u1')
                atlas.append(dict(w=w,h=h,rgb=encode(rgb[indexed].tobytes())))
            elif a>>24 in (5,6):
                entries.extend([len(atlas)-1]*((a>>24)-4))
        assert len(entries)==len(tris)
        if bone==15:
            from scripts.gengar_tongue_geometry import CAVITY_SOURCE_TRIANGLES, SURFACE_SOURCE_TRIANGLES
            cut=len(CAVITY_SOURCE_TRIANGLES)
            assert len(tris)==cut+len(SURFACE_SOURCE_TRIANGLES)
            tris,entries=tris[cut:],entries[cut:]
        materials.extend(entries)
        for tri in tris:
            for v in tri:
                # Approximate studio light for the offline silhouette sheet.
                normal=np.array([(k+128)%256-128 for k in v[6:9]])/127
                light=round(245+110*np.dot(normal,[-.35,.8,.48]))
                indices.extend((len(verts),v[4]/32,v[5]/32,light,light,light))
                verts.append((j,*v[:3]))
    model=dict(verts=floats(verts),corners=floats(indices),material=encode(bytes(materials)),atlas=atlas,scale=1)
    return joints,model


def punches(E,D):
    from scripts.gengar_figatree_runtime import simulate
    d=(E/'Gengar/character.bin').read_bytes()
    jab=(E/'Gengar/animations/JAB_1.bin').read_bytes()
    joints,model=gengar_mesh(d)
    frames=[]
    for t in range(19):
        sample=simulate(jab,d,t,1)
        w=np.zeros((25,3,4))
        w[:len(joints)]=np.asarray(sample['world'])[joints,:3]
        frames.append(w)
    w,h=188,206
    meta=dict(width=w,height=h,ground=h-10,scale=.23,actors=[
        dict(mesh=model,clips=dict(pair=dict(n=len(frames),world=floats(frames))))])
    calls=[(0,'pair',t,a) for a in (-50,0,-90) for t in (0,2,4,5,7,10,11,15,18)]
    data=json.dumps(meta)+'\n'+json.dumps(calls)
    raw=subprocess.check_output(['node',str(R)],input=data.encode())
    sheet=Image.new('RGB',(9*w,3*(h+20)),(17,24,33))
    draw=ImageDraw.Draw(sheet)
    for i,(_,_,t,a) in enumerate(calls):
        x,y=i%9*w,i//9*(h+20)
        sheet.paste(Image.frombytes('RGBA',(w,h),raw[i*w*h*4:(i+1)*w*h*4]),(x,y+20))
        marker='Right' if t in (4,5) else 'Left' if t in (10,11) else ''
        draw.text((x+6,y+3),f'{t}    {marker}',fill='#7ceaff' if marker else 'white')
    sheet.save(D/'Gengar.png')
