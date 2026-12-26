"""Single clock for keyed contact poses, commands and the review pages. Half-open hit windows."""
from collections import namedtuple
Hit=namedtuple('Hit','start stop joints damage angle base growth')
HITS={
    'FTILT_HIGH':[Hit(7,11,(16,15),8,66,21,77)],
    'FTILT':[Hit(7,11,(16,15),8,39,21,77)],
    'FTILT_LOW':[Hit(7,11,(16,15),8,27,21,77)],
    'UTILT':[Hit(6,12,(10,9),7,92,32,75)],
    'DTILT':[Hit(6,10,(23,21),6,72,24,64)],
    'DASH_ATTACK':[Hit(8,14,(14,15),10,50,28,85)],
    'FSMASH':[Hit(14,18,(16,10,15),15,38,33,94)],
    'USMASH':[Hit(12,17,(10,16,9),14,87,32,96)],
    'DSMASH':[Hit(12,16,(23,21),11,35,27,91),Hit(23,27,(28,26),12,137,27,91)],
    'NAIR':[Hit(5,13,(9,15,6),7,53,20,75)],
    'FAIR':[Hit(10,14,(16,15),12,280,23,84)],
    'BAIR':[Hit(7,12,(16,15),11,42,30,90)],
    'UAIR':[Hit(6,11,(10,9),9,87,28,83)],
    'DAIR':[Hit(11,17,(28,26),12,270,19,84)]
}
LAND={'NAIR':(20,10),'FAIR':(28,17),'BAIR':(23,13),'UAIR':(19,11),'DAIR':(32,19)}
MOVES=dict(FTILT_HIGH=26,FTILT=26,FTILT_LOW=26,UTILT=25,DTILT=24,DASH_ATTACK=38,
           FSMASH=43,USMASH=41,DSMASH=47,NAIR=30,FAIR=38,BAIR=32,UAIR=28,DAIR=43,
           GRAB=24,GRAB_PULL=14,THROW_F=36,THROW_B=40)
MOVES.update({'LANDING_'+k:v[1] for k,v in LAND.items()})
MARKERS={'GRAB':{'CATCH':7,'CLEAR':10},'THROW_F':{'RELEASE':16},'THROW_B':{'RELEASE':18}}
for k,events in HITS.items():
    MARKERS[k]={label+str(i):tick for i,event in enumerate(events,1)
                for label,tick in [('CONTACT',event.start),('CLEAR',event.stop)]}
    if k in LAND:MARKERS[k]['AUTO_CANCEL']=LAND[k][0]
def poses(k):
    a,b=HITS[k][0][:2]
    return (k,-66,[a-4,a,(a+b)//2,b+2,MOVES[k]-4])
panels={
    'strips':[poses(k) for k in list(HITS)[:5]],
    'paint':[poses(k) for k in list(HITS)[5:9]]+[('DSMASH',-80,[16,20,23,26,32])],
    'air':[poses(k) for k in LAND],
    'knees':[('LANDING_'+k,-44,[0,2,4,n//2,n]) for k,(_,n) in LAND.items()],
    'throws':[('GRAB',-52,[0,4,7,10,17]),('GRAB_PULL',-67,[0,4,7,11,14]),
              ('THROW_F',-74,[0,9,14,16,22]),('THROW_B',-74,[0,9,14,18,24])]}
