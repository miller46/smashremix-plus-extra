"""Check each rendered pose and clip connection at native frame boundaries."""
from build import *
import numpy as np
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
dest=OUT/sys.argv[1]
data=json.loads((dest/'actor.json').read_bytes())
motion=data['motion']
stats={}
for name,rows in motion.items():
    if name.startswith('old'):continue
    a=np.asarray(rows);r=a[:,:,:,:3]/1.05
    angles=np.degrees(np.arccos(np.clip((np.sum(r[1:]*r[:-1],axis=(2,3))-1)/2,-1,1)))
    step=np.linalg.norm(np.diff(a[:,:,:,3],axis=0),axis=2)
    feet=a[:,:,:,3][:,[19,24],:]
    limit=7 if name=='newUSP_GROUND' else len(feet)
    drift=np.linalg.norm(feet[:limit]-feet[0],axis=2)
    stats[name]=dict(ticks=len(a)-1,angular_step=float(angles.max()),shin_step=float(angles[:,[17,22]].max()),
        peak_joint_position_step=float(step.max()),boot_travel=float(drift.max()))
    print(name,len(a)-1,'peak/boot angle',round(angles.max(),1),round(angles[:,[17,22]].max(),1),'cuff travel',round(drift.max(),2))
    assert np.isfinite(a).all()
    if name.endswith('_GROUND') or name=='newLANDING_SPECIAL':
        assert drift.max()<2.0
for name in ('newUSP_GROUND','newUSP_AIR','newFALL_SPECIAL'):
    assert np.allclose(motion[name][-1],motion['newFALL_SPECIAL'][0],atol=.1)
(dest/'motion-checks.json').write_text(json.dumps(stats,indent=2))
