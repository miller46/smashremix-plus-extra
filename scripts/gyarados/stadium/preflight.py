"""Look for lost low contacts before assembly. The sealed ROM is verified separately."""
from reach import coverage
from review import *
from combat import times,commands
import re
lease()
roster=read(ROOT/'artifacts/dragonite/stadium/D7/roster.json')
# Retain D7 as an extra sparring partner in this development-only check.
roster['GYARADOS']=dict(roster['DRAGONITE'])
routes={}
for n in read(PKG/'animation_sources.json')['bindings']:
    key=n.split('_')[0] if n.startswith(('FTILT','FSMASH')) else n
    if n.endswith('AIR'):continue
    if key in times:t=times[key][0];src=commands(n)
    elif n in ('RAGE_GROUND','BEAM_GROUND','USP_GROUND','GRAB'):
        t,fn={'RAGE_GROUND':(9,'GyaradosSpecials'),'BEAM_GROUND':(11,'beam'),'USP_GROUND':(7,'recovery_data'),'GRAB':(10,'grabs_data')}[n]
        src=(PKG/(fn+'.asm')).read_text()
    else:continue
    w=decode(n)
    routes[n]=dict(volumes={})
    chunks=src.split('Moveset.END_HITBOXES()')[1:]
    for tick,part in zip((11,19,27) if n=='BEAM_GROUND' else (t,),chunks):
        hit=[]
        for line in re.findall(r'HITBOX\((.*?)\)',part):
            j,_,_,x,y,z,r,*_=map(int,line.split(','))
            # Moveset.HITBOX writes size << 1. The source already uses radius.
            hit.append([*((w[tick,j-4]@np.array([x,y,z,1]))*1.5),r])
        assert hit,n
        routes[n]['volumes'][str(tick)]=hit
print('Pulses',np.round(decode('RAGE_GROUND')[[10,16,22],6,:,3]*1.5))
results=coverage(routes,roster)
assert all(not k['misses'] for k in results.values())
