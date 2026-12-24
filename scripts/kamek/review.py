"""Recreate actor transforms from the installed compact motion streams."""
from view import *
from scripts.blitz_humanoid.animation import decode_track,unpack_pose
from scripts.blitz_humanoid.profile import target
def decode(name,record=None):
    row=record or read(PKG/'animation_sources.json')['bindings'][name]
    f=PKG/'animations'/f'{name}.bin'
    assert sha(f)==row['sha256']
    data=f.read_bytes();offsets=[target(data,i*4) for i in range(26)]+[len(data)]
    tracks=[]
    for j in range(25):
        k=j+int(row['hidden_prefix'])
        tr=decode_track(data[offsets[k]:offsets[k+1]])
        assert (tr.duration,tr.loop)==(row['duration'],row['loop'])
        tracks.append(tr)
    out=[]
    for tick in range(row['duration']+1):
        w=[]
        for j,tr in enumerate(tracks):
            x,y,z,a,b,c,*scale=unpack_pose(tr.sample(tick))
            local=np.eye(4);local[:3,:3]=(rz(z)@ry(y)@rx(x))*scale;local[:3,3]=(a,b,c)
            w.append(w[parent[j]]@local if j else local)
        out.append(np.stack(w)[:,:3,:])
    return np.array(out)
def survey(folder,names):
    table=read(PKG/'animation_sources.json')['bindings']
    parts={s:decode(s,table[s]) for s in names}
    team=actor(clips=parts)
    frames=[];labels=[]
    for s,w in parts.items():
        for k,t in enumerate(np.linspace(0,len(w)-1,6).astype(int).tolist()):
            frames.append((0,s,t,-90 if k!=4 else -32));labels.append(s+' '+str(t))
    sheet(raster([team],frames,156,.166),6,folder,labels)
if __name__=='__main__':
    lease()
    survey(OUT/(sys.argv[1]+'.png'),sys.argv[2:])
