from review import *
from acting import pose
lease()
frames=[];labels=[];clips={}
for s,tests in [('IDLE',[0,24,78,98]),('RAGE_GROUND',[0,9,14,25]),('USMASH',[11,14,16,18]),('JAB_1',[2,5,7,10]),('BEAM_GROUND',[12,22,29,49]),('BAIR',[1,9,16,24]),('USP_GROUND',[5,9,18,31])]:
    raw=(ABI/'animations'/(s.replace('RAGE','BONESAW')+'.bin')).read_bytes() if not s.startswith('BEAM') else None
    n=66 if raw is None else decode_track(raw[target(raw,4):target(raw,8)]).duration
    w=clips[s]=np.stack([pose(s,t,n)[:25] for t in range(n+1)])
    for t in tests:
        frames.append((0,s,t,-90));labels.append(s+' '+str(t))
    print(s,np.round(w[tests,6,:,3]).astype(int).tolist())
sheet(raster([actor(clips=clips)],frames,226,.099,.8),4,OUT/'sketch.png',labels)
