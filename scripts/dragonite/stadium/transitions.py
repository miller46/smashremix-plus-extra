"""Look at the end of one action against the start of the next. No game blending."""
from review import *
from acting import pose
lease()
folder=OUT/sys.argv[1]
new=read(folder/'actor.json')
rows=read(PKG/'animation_sources.json')['bindings']
joins=[('ENTRANCE_SETTLE','IDLE'),('IDLE','WALK_MEDIUM'),('DASH','RUN'),('RUN','RUN_TURN'),
       ('RUN_BRAKE','IDLE'),('CROUCH','CROUCH_IDLE'),('JUMP_SQUAT','JUMP_F'),('AIR_JUMP_F','AIR_JUMP_F'),
       ('JUMP_B','FALL'),('FALL_AERIAL','LANDING_LIGHT'),('USP_AIR','FALL_SPECIAL'),
       ('FALL_SPECIAL','LANDING_SPECIAL'),('JAB_1','JAB_2'),('DAIR','LANDING_DAIR'),
       ('RAGE_GROUND','IDLE'),('BEAM_AIR','FALL'),('THROW_B','IDLE'),('TAUNT','IDLE')]
frames=[];labels=[]
for start,end in joins:
    t=11 if start=='JAB_1' else rows[start]['duration']
    if start=='DAIR':t=22
    for s,k in [(start,t-4),(start,t),(end,0),(end,4)]:
        frames.append((0,s,k,-90))
        labels.append(s+'  '+str(k))
sheet(raster([new],frames,133,.078/new['mesh']['scale'],.84),8,folder/'Transitions.png',labels)
# Compare all 25 visible joint transforms with the rig's source pose.
worst={}
for s,r in rows.items():
    export=decode(s,r)
    spans=[]
    for t,w in enumerate(export):
        source=pose(s,0 if r['loop'] and t==r['duration'] else t,r['duration'])[:25]
        keep=[j for j in range(25) if j!=13]
        spans.append(np.linalg.norm((w-source)[keep,:,3],axis=-1).max())
    worst[s]=dict(peak=float(max(spans)),tick=int(np.argmax(spans)),samples=len(spans))
print('Largest joint deviations in runtime units',sorted(worst.items(),key=lambda p:-p[1]['peak'])[:3])
assert max(r['peak'] for r in worst.values())<8
write(folder/'transitions.json',dict(joins=joins,source_fit=worst))
