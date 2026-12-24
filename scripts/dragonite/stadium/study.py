"""Before packing, inspect the whole rise, flop and landing at match scale."""
from review import *
from acting import pose
lease()
rows=read(PKG/'animation_sources.json')['bindings']
slots={'USP_GROUND':[0,4,7,10,12,14,16,18,20,22,26,39],
       'FALL_SPECIAL':[0,4,8,13,18,24],
       'LANDING_SPECIAL':[0,2,3,5,7,9,11,13,15,17,19,22],
       'AIR_JUMP_B':[0,4,8,12,17,28]}
parts={s:np.array([pose(s,t,rows[s]['duration'])[:25] for t in range(max(ticks)+1)]) for s,ticks in slots.items()}
new=actor(clips=parts)
frames=[(0,s,t,-90) for s,ticks in slots.items() for t in ticks]
labels=[s+' '+str(t) for _,s,t,_ in frames]
sheet(raster([new],frames,208,.127,.81),6,OUT/'flop.png',labels)
v=np.frombuffer(base64.b64decode(new['mesh']['verts']),np.float32).reshape(-1,4)
for _,s,t,_ in frames:
    if s!='LANDING_SPECIAL' and s!='USP_GROUND':continue
    w=parts[s][t]
    def floor(j):
        q=v[v[:,0]==j,1:]
        return round((q@w[j,1,:3]+w[j,1,3]).min())
    print(s,t,*(floor(j) for j in (2,8,15,16,19,10)))
