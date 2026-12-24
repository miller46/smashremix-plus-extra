"""Side-on study of new actions against the prior release at matching scale."""
from review import *
from acting import pose
lease()
slots={'RAGE_GROUND':14,'USP_GROUND':4,'UTILT':11,'USMASH':16,'UAIR':9,'DAIR':18,
    'DSMASH':34,'RUN':3,'TURN':6,'GRAB':1,'THROW_B':46,'FALL_SPECIAL':4}
rows=read(PKG/'animation_sources.json')['bindings']
old=read(OUT/sys.argv[1]/'actor.json')
if len(sys.argv)>2:
    new=read(OUT/sys.argv[2]/'actor.json')
    current=sys.argv[2]
else:
    new=actor(clips={s:np.array([pose(s,t,rows[s]['duration'])[:25] for t in range(k+1)]) for s,k in slots.items()})
    current='draft'
frames=[(i,s,t,-90) for s,t in slots.items() for i in [0,1]]
labels=[(sys.argv[1] if not i else current)+'  '+s+'  '+str(t) for i,s,t,_ in frames]
sheet(raster([old,new],frames,219,.130,.83),4,OUT/(current+'-comparison.png'),labels)
