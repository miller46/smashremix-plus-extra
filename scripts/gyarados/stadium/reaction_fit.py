"""Adapt the native bank to contiguous arches while keeping event and root tracks."""
from body import *
from scripts.drmundo import retarget_inherited_bank as bank
from scripts.drmundo import retarget_shield_pose as guard

native=bank.transport
build=bank.build_variant
resource=None
tailored={0x624:'ROLL_F',0x625:'ROLL_B',0x64a:'PICK',0x620:'TECH',0x617:'RISE',0x608:'LOW',0x600:'HIGH'}
local={};counter={}
def adapt(data,detail,old,new):
    global resource
    resource=detail['resource']
    local.clear();counter.clear()
    if resource in tailored:
        from acting import pose
        count=next(t['events']['duration'] for t in detail['tracks'] if t['body_index']==0)
        for tick in range(count+1):
            w=np.tile(np.eye(4),(26,1,1))
            w[:,:3]=pose('NATIVE_'+tailored[resource],tick,count)
            for j in range(25):
                local.setdefault(j,[]).append(np.linalg.inv(w[parent[j]])@w[j] if j else w[j])
    return build(data,detail,old,new)
def serpent(old,new,pose,previous=None):
    j=new['index']
    if j in local and j not in (13,14):
        t=counter.get(j,0);counter[j]=t+1
        return bank.JA.decompose(local[j][t],previous)
    if j in (0,1,13,25):
        out=native(old,new,pose,previous)
        # Keep the native steering, movement and hidden parent controls. A
        # human somersault at hip height would put the crest below the floor.
        if j in (0,1) and resource is not None and (0x600<=resource<=0x610 or
                0x612<=resource<=0x625 or 0x641<=resource<=0x64c):
            if j==0:
                out['ty']=405+.085*(out['ty']-360)
                out['rx']=.095*sin(pose['rx'])
                out['ry']=.19*sin(pose['ry'])
                out['rz']=.08*sin(pose['rz'])
            else:
                out['rx']=.36*sin(pose['rx'])
                out['ry']=.21+.47*sin(pose['ry']-.21)-.58*sin(pose['rz'])
                out['rz']=.18*sin(pose['rz'])
        return out
    # Independent arm/leg rotations would tear adjacent rings apart. Keep the
    # native root motion and only transmit a small part of the local impulse.
    a=bank.values(old['bind_local']);b=bank.values(new['bind_local'])
    for k in ('rx','ry','rz'):
        amplitude={2:.165,8:.094,10:.068,11:.068,24:.093}.get(j,.024)
        b[k]+=amplitude*sin(pose[k]-a[k])
    return b
if __name__=='__main__':
    lease()
    kind=sys.argv.pop(1)
    bank.build_variant=adapt
    bank.transport=guard.transport=serpent
    (guard if kind=='shield_pose' else bank).main()
