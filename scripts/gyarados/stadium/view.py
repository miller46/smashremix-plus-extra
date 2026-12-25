"""Rasterize the packed geometry and decoded motion with the project's offline viewer."""
from body import *
import base64,subprocess
from PIL import Image,ImageDraw,ImageFont
def b64(data,kind='f'):return base64.b64encode(np.asarray(data,dtype=kind).tobytes()).decode()
js=OUT/'raster.cjs'
if os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1':
    OUT.mkdir(parents=True,exist_ok=True)
    source=(ROOT/'scripts/ninja_rebuild/raster.js').read_text()
    # Magenta is reserved for transparent texels in our offline preview.
    js.write_text(source.replace('for(let channel=0;', '''if(tex[tileOffset]==255 && tex[tileOffset+1]==0 && tex[tileOffset+2]==255)continue;
                    buf[at]=z;
                    for(let channel=0;''').replace('buf[at]=z;\n                    if(p.silhouette)', 'if(p.silhouette)'))
def model(original=False):
    verts=[];corners=[];materials=[]
    if original:
        atlas=[]
        for i in range(25):
            src=np.array(Image.open(SRC/f'{i}.png').convert('RGBA'))
            src[src[:,:,3]<128,:3]=[255,0,255]
            atlas.append(src[:,:,:3])
        rows=[(j,(pts-xyz[j])@R[j],uv*[atlas[k].shape[1],atlas[k].shape[0]],k,[shade]*3) for j,pts,uv,k,shade in mesh(False)]
    else:
        record=read(OUT/'model.json')
        data=(PKG/'character.bin').read_bytes()
        atlas=[];mats={}
        for t in record['textures']:
            mat=data[t['offset']:t['offset']+t['bytes']]
            assert hashlib.sha256(mat).hexdigest()==t['sha256']
            q=np.frombuffer(mat,'>u2').reshape(t['height'],t['width'])
            mats[t['sha256']]=len(atlas)
            atlas.append(np.stack([((q>>i)&31)*255//31 for i in (11,6,1)],-1))
            atlas[-1][(q&1)==0]=[255,0,255]
        rows=[(t['joint'],t['vertices'],np.array(t['uv'])/32,mats[t['texture_sha256']],t['color'][:3]) for t in record['packed_triangles']]
    if not original and (OUT/'props.json').exists():
        import magic
        for key,at in read(OUT/'props.json').items():
            if at<len(data):
                atlas.append(np.full((1,1,3),255,dtype=np.uint8))
                for v,c in magic.triangles(data,at):
                    rows.append(({'beam':14,'breath':13,'surge':20}[key],v,np.zeros((3,2)),len(atlas)-1,c))
    for j,pts,st,k,rgb in rows:
        materials.append(k)
        for v,coord in zip(pts,st):
            corners.append([len(verts),*coord,*rgb])
            verts.append([j,*v])
    return dict(verts=b64(verts),corners=b64(corners),material=b64(materials,'B'),scale=1,
        atlas=[dict(w=a.shape[1],h=a.shape[0],rgb=b64(a,'B')) for a in atlas])
def actor(original=False,clips=None):
    if clips is None:clips={'rest':[np.concatenate([R,xyz[:,:,None]],axis=-1)[:25]]}
    def visible(s,v):
        w=np.array(v,copy=True)
        # Slot 13 is invisible in the fighter. In the viewer it selects the
        # other display of the same physical socket.
        w[:,13]=w[:,14] if s.startswith('RAGE_') else 0
        w[:,20]=w[:,14] if s.startswith('USP_') else 0
        if not s.startswith('BEAM_'):w[:,14]=0
        return dict(n=len(v),world=b64(w))
    return dict(mesh=model(original),clips={s:visible(s,v) for s,v in clips.items()})
def raster(actors,frames,size=360,scale=.44,ground=.86):
    cfg=dict(width=size,height=size,scale=scale,ground=int(size*ground),actors=actors)
    raw=subprocess.check_output(['node',js],input=(json.dumps(cfg)+'\n'+json.dumps(frames)).encode())
    assert len(raw)==len(frames)*size**2*4
    return [Image.fromarray(x[:,:,:3]) for x in np.frombuffer(raw,np.uint8).reshape(-1,size,size,4)]
def sheet(frames,n,path,labels=None):
    a=frames[0].width;b=frames[0].height
    im=Image.new('RGB',(n*a,(len(frames)+n-1)//n*b),'#161e32')
    for i,frame in enumerate(frames):
        x,y=i%n*a,i//n*b;im.paste(frame,(x,y))
        if labels:ImageDraw.Draw(im).text((x+5,y+5),labels[i],fill='white')
    im.save(path)
