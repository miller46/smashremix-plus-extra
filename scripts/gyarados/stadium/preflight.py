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
        t,fn={'RAGE_GROUND':(13,'GyaradosSpecials'),'BEAM_GROUND':(11,'beam'),'USP_GROUND':(7,'recovery_data'),'GRAB':(10,'grabs_data')}[n]
        src=(PKG/(fn+'.asm')).read_text()
    else:continue
    hit=[]
    w=decode(n)
    for line in re.findall(r'HITBOX\((.*?)\)',src.split('HITBOX(',1)[0]+'HITBOX('+src.split('HITBOX(',1)[1].split('END_HITBOXES',1)[0]):
        j,_,_,x,y,z,r,*_=map(int,line.split(','))
        hit.append([*((w[t,j-4]@np.array([x,y,z,1]))*1.5),r])
    routes[n]=dict(volumes={str(t):hit})
    if n=='BEAM_GROUND':routes[n]['volumes'].update({'19':hit,'27':hit})
print('Pulses',np.round(decode('RAGE_GROUND')[[14,20,26],6,:,3]*1.5))
coverage(routes,roster)
