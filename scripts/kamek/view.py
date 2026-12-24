"""Rasterize the packed geometry and decoded motion with the project's offline viewer."""
from body import *
import base64,subprocess
from PIL import Image,ImageDraw,ImageFont
def b64(data,kind='f'):return base64.b64encode(np.asarray(data,dtype=kind).tobytes()).decode()
js=ROOT/'scripts/ninja_rebuild/raster.js'
def model(original=False):
    verts=[];corners=[];materials=[]
    if original:
        atlas=textures()
        rows=[(j,(pts-xyz[j])@R[j],uv*[atlas[k].shape[1],atlas[k].shape[0]],k,[shade]*3) for j,pts,uv,k,shade in mesh(False)][:913]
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
        rows=[(t['joint'],t['vertices'],np.array(t['uv'])/32,mats[t['texture_sha256']],t['color'][:3]) for t in record['packed_triangles']]
    if not original and (OUT/'props.json').is_file():
        import magic
        p=read(OUT/'props.json')
        if max(p.values())<len(data):
            atlas.append(np.full((1,1,3),255,dtype=np.uint8))
            for key,index in [('broom',14),('sigil',13)]:
                for v,c in magic.triangles(data,p[key]):rows.append((index,v,np.zeros((3,2)),len(atlas)-1,c))
    for j,pts,st,k,rgb in rows:
        materials.append(k)
        for v,coord in zip(pts,st):
            corners.append([len(verts),*coord,*rgb])
            verts.append([j,*v])
    return dict(verts=b64(verts),corners=b64(corners),material=b64(materials,'B'),scale=1,
        atlas=[dict(w=a.shape[1],h=a.shape[0],rgb=b64(a,'B')) for a in atlas])
def actor(original=False,clips=None):
    if clips is None:clips={'rest':[np.concatenate([R,xyz[:,:,None]],axis=-1)[:25]]}
    # Raster has no dynamic display pointers. Use the empty item slot as a
    # second draw slot only in the viewer, copying the actual accessory pose.
    def display(name,v):
        a=np.array(v,copy=True)
        a[:,13]=a[:,14] if name.startswith('HEX_') else 0
        if not name.startswith('USP_'):a[:,14]=0
        return dict(n=len(v),world=b64(a))
    return dict(mesh=model(original),clips={s:display(s,v) for s,v in clips.items()})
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
if __name__=='__main__':
    lease()
    frames=raster([actor(True),actor()],[(i,'rest',0,d) for i in (0,1) for d in (0,-90)])
    sheet(frames,2,OUT/'fit.png',['DS / front','DS / side','Native / front','Native / side'])
