"""Verify the visible Hydro Pump span and measure movement through both arches.
Free flight in profile. Deliberately excludes moving platforms and hit responses.
"""
from review import *
from plasma import cel
import magic

lease()
folder=OUT/sys.argv[1]
receipt=read(folder/'build.json') if folder.name!='study' else dict(sha256=None)
if receipt['sha256']:assert sha(next(folder.glob('*.z64')))==receipt['sha256']
verified=read(folder/'water.json') if receipt['sha256'] else None
frames=read(OUT/'spell.json')
if verified:assert list(map(len,frames))==verified['triangles']
cells=[np.array([[v[:2] for v,c in tri] for tri in frame]) for frame in frames]
# The compiled check already reads back every vertex and display pointer.
blob=(PKG/'character.bin').read_bytes()
spray=np.array([pts for pts,c in magic.triangles(blob,read(OUT/'props.json')['breath'])])
spray=np.concatenate((spray,np.ones((*spray.shape[:-1],1))),axis=-1)
def intervals(tris):
    # Intersect every triangle with the jet centerline (y = 0).
    a=tris;b=np.roll(tris,-1,axis=1)
    x,y=a[...,0],a[...,1]
    dx,dy=b[...,0]-x,b[...,1]-y
    with np.errstate(divide='ignore',invalid='ignore'):
        edge=np.where(y==0,x,np.where(y*b[...,1]<=0,x-y*dx/dy,np.nan))
    left=np.where(np.isfinite(edge),edge,np.inf).min(1)
    right=np.where(np.isfinite(edge),edge,-np.inf).max(1)
    return sorted(zip(left[left<=right],right[left<=right]))

def continuity(slot,vy):
    pose=decode(slot)
    mouths=pose[:,6,[2,1],3]*1.5
    theta=vy*(.009232-.000000218*vy*vy)
    basis=np.array([[cos(theta),-sin(theta)],[sin(theta),cos(theta)]])
    rows=[]
    for tick in range(10,35):
        origin=mouths[tick]
        # Include the actual cone attached to this jaw at this tick.
        collar=spray@pose[tick,14].T*1.5
        pieces=[(collar[:,:,[2,1]]-origin)@basis]
        for release in (10,16,22):
            age=tick-release
            if age<0:continue
            point=(mouths[release]-origin+[108*age,vy*age])@basis
            if release==10:front=point[0]
            pieces.append(cells[cel(age)]+point)
        end=0.;maxgap=0.
        for l,r in intervals(np.vstack(pieces)):
            if l>front:break
            maxgap=max(maxgap,l-end)
            end=max(end,r)
        gap=max(0.,maxgap,front-end)
        rows.append(dict(frame=tick,gap=round(float(gap),3),extent=round(float(front),2)))
    print(slot,vy,'largest break',max(r['gap'] for r in rows))
    return rows
jets={s+str(vy):continuity(s,vy) for s in ('RAGE_GROUND','RAGE_AIR') for vy in (-60,-30,0,30,60)}
motion={}
for s in ('IDLE','WALK_SLOW','WALK_MEDIUM','WALK_FAST','DASH','RUN','AIR_JUMP_F','AIR_JUMP_B','FALL','FALL_AERIAL','FALL_SPECIAL'):
    w=decode(s)
    motion[s]={str(j):np.ptp(w[:,j,:,3],axis=0).round(2).tolist() for j in (8,7,1,17,19,24)}
    print(s,'vertical movement / head, belly, arch, fan',*[motion[s][str(k)][1] for k in (8,1,19,24)])
    if s in ('RUN','AIR_JUMP_F','AIR_JUMP_B','FALL','FALL_AERIAL'):
        assert np.ptp(w[:,1,1,3])>120 and np.ptp(w[:,24,1,3])>85
    if read(PKG/'animation_sources.json')['bindings'][s]['loop']:
        assert np.array_equal(w[0],w[-1])
write(folder/'continuity.json',dict(sha256=receipt['sha256'],jets=jets,excursions=motion,
      scope='Stationary release in side projection through frame 34. No collision, terrain, reflection or actor travel.'))
assert all(row['gap']<.01 for rows in jets.values() for row in rows)
