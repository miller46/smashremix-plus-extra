"""Review packed trajectories, heel contact, loop closure and transition gaps."""
from core import *
import numpy as np
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
dest=OUT/sys.argv[1]
actor=read(dest/'actor.json')
vertices=np.array(actor['v'])
groups=[np.c_[vertices[vertices[:,0]==i,1:],np.ones((vertices[:,0]==i).sum())] for i in range(26)]
def pts(a,i):
    return groups[i]@a[:,i].transpose(0,2,1)
def pose(slot,base=False):
    return np.array(actor['motion'][('old' if base else 'new')+slot])
stats={}
for slot,(action,n,loop) in SLOTS.items():
    a=pose(slot)
    assert np.isfinite(a).all()
    left,right=pts(a,19),pts(a,24)
    h=np.minimum(left[:,:,1].min(axis=1),right[:,:,1].min(axis=1))
    stride=abs(a[:,19,2,3]-a[:,24,2,3])
    blade=pts(a,12)[:,:,1].min(axis=1)
    r=a[:,:,:,:3]/1.05
    angle=np.rad2deg(np.arccos(np.clip(((r[1:]*r[:-1]).sum(axis=(2,3))-1)/2,-1,1)))
    pos=np.linalg.norm(np.diff(a[:,:,:,3],axis=0),axis=2)
    ix=np.unravel_index(angle.argmax(),angle.shape)
    over=float(abs(a[0]-a[-1]).max())
    print(slot,'boot %.1f..%.1f step %.1f blade %.1f (%d) rotation %.1f joint %d t%d move %.0f'%(
        h.min(),h.max(),stride.max(),blade.min(),blade.argmin(),angle.max(),ix[1],ix[0],pos.max()))
    stats[slot]=dict(boot_min=h.min(),boot_max=h.max(),stride=stride.max(),blade_min=blade.min(),
        peak_change_deg=angle.max(),peak_distance=pos.max(),loop_error=over if loop else None)
    if loop:assert over<1,slot
    if slot=='RUN':
        for foot,u in [(left,4),(right,14)]:
            print('heel residual',u,(foot[u+1]-foot[u]).mean(axis=0)+np.array([0,0,75]))
            stats[slot]['contact'+str(u)]=((foot[u+1]-foot[u]).mean(axis=0)+np.array([0,0,75])).tolist()
joins=[]
for s,t,r,v,flip in [
    ('IDLE',0,'DASH',0,0),('DASH',16,'RUN',0,0),('DASH',17,'RUN',0,0),
    ('RUN',0,'RUN_BRAKE',0,0),('RUN_BRAKE',-1,'IDLE',0,0),
    ('TURN',-1,'IDLE',0,1),('RUN',0,'RUN_TURN',0,0),('RUN_TURN',-1,'RUN',0,1),
    ('CROUCH',-1,'CROUCH_IDLE',0,0),('CROUCH_IDLE',-1,'CROUCH_END',0,0),('CROUCH_END',-1,'IDLE',0,0),
    ('JUMP_SQUAT',3,'JUMP_F',0,0),('JUMP_SQUAT',4,'JUMP_B',0,0),
    ('JUMP_F',-1,'FALL',0,0),('JUMP_B',-1,'FALL',0,0),('FALL',0,'AIR_JUMP_F',0,0),
    ('FALL',0,'AIR_JUMP_B',0,0),('AIR_JUMP_F',-1,'FALL_AERIAL',0,0),('AIR_JUMP_B',-1,'FALL_AERIAL',0,0),
    ('USP_AIR',40,'FALL_SPECIAL',0,0),('LANDING_LIGHT',-1,'IDLE',0,0),
    ('LANDING_HEAVY',-1,'IDLE',0,0),('LANDING_SPECIAL',-1,'IDLE',0,0)]:
    a=pose(s)[t,:25];b=pose(r)[v,:25]
    if flip:b[:,[0,2]]*=-1
    gap=max(np.linalg.norm(x@(a[j]-b[j]).T,axis=1).max() for j,x in enumerate(groups[:25]) if len(x))
    if gap>1:print('join',s,t,r,v,round(gap,3))
    joins.append(dict(first=[s,t],next=[r,v],peak_vertex_gap=gap))
save(dest/'measurements.json',dict(actions=stats,joins=joins))
