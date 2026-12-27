"""Split at the actual skin boundaries. Sample albedo before reducing the panels."""
import sys
from source import *
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human')]
from review import floats, encode, render

def albedo(tid,uv):
    # The supplied diffuse/light composite is three slots after the previous
    # sheet. Its companion two slots earlier contains the bright cel base.
    def sample(i):
        tex=np.array(Image.open(DATA/f'Texture_{i}.png').convert('RGB'),float)
        h,w,_=tex.shape
        u,v=uv.mean(1).T
        return tex[(-v*h).astype(int)%h,(u*w).astype(int)%w]
    return (.75*sample(tid-2)+.25*sample(tid)) if tid in (3,7,23) else sample(tid)

def source_view(parts):
    actors=[]
    for truck in (False,True):
        rows=[(p,c) for (j,p,c) in parts if (j=='truck')==truck]
        v=np.concatenate([p for p,c in rows]).reshape(-1,3)
        c=np.concatenate([c for p,c in rows])
        if truck:v[:,2]+=2.08
        v*=100 if truck else 72
        mesh=dict(verts=floats(np.c_[np.zeros(len(v)),v]),
                  corners=floats(np.c_[np.arange(len(v)),np.zeros((len(v),2)),c.repeat(3,0)]),
                  material=encode(bytes(len(c))),scale=1,atlas=[dict(w=1,h=1,rgb=encode(b'\xff'*3))])
        actors.append(dict(mesh=mesh,clips=dict(rest=dict(n=1,world=floats(np.tile(np.eye(4)[:3],(25,1,1)))))))
    meta=dict(width=330,height=333,scale=.466,ground=318,actors=actors)
    frames=render(meta,[(k,'rest',0,a) for k in (0,1) for a in (0,-90)])
    pic=Image.new('RGB',(660,666))
    for i,f in enumerate(frames):pic.paste(f,(330*(i%2),333*(i//2)))
    pic.save(OUT/'source.png')

def split():
    pieces={}
    parts=[]
    for name,f,uv,owners,tid in read():
        truck='TRANS' in name
        if 'Trailer' in name: continue
        rgb=albedo(tid,uv)
        n=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0])
        n/=np.maximum(1e-9,np.linalg.norm(n,axis=1)[:,None])
        parts.append(('truck' if truck else 'robot',f,np.clip(rgb*(.86+.15*n[:,1:2]+.13*n[:,2:3]),0,255)))
        for j in sorted(set(owners)):
            sel=owners==j
            if 'FACE' in name or 'full' in name or 'Lights' in name:continue
            key=j
            if truck:
                key='T'+('stack' if 'Smokestack' in name else 'cab' if j.startswith('Smoke') or j=='Truck' else j)
            elif j.startswith('ShoulderSwivel'):key='Spine02'
            elif tid==11:key='Glass'
            coords=f[sel]
            colors=rgb[sel]
            pieces.setdefault(key,[]).extend(zip(coords.tolist(),colors.tolist()))
    source_view(parts)
    (OUT/'panels.json').write_text(json.dumps(pieces))
    (OUT/'provenance.json').write_text(json.dumps(dict(archive=ZIP.name,sha256=sha(ZIP),
        origin='Jack / Transformers Devastation PC. DAE metadata lists Blender User, Blender 2.75. Ripper unspecified.',
        inputs={f.name:sha(f) for f in sorted(DATA.glob('*'))}),indent=2)+'\n')
if __name__=='__main__':split()
