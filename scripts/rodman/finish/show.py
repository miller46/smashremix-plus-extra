"""Presentation, live-ball reactions and the one-handed ledge grab."""
from math import sin,cos,pi
from .motion import body,GUARD,neutral,descent,posture,blend,gate
from .contact import sequence,plant

MOVES=dict(TEETER_START=8,TEETER=58,CLIFF_CATCH=4,CLIFF_WAIT=56,
           ENTRY_START=90,ENTRY_END=30,TAUNT=60,MENU_VICTORY_1=66,MENU_VICTORY_2=63,
           MENU_VICTORY_3=64,MENU_LOSE=54)
for side in ('HIGH','MID','LOW','AIR'):
    for strength,n in enumerate([12,24,30],1):MOVES[f'HURT_{side}_{strength}']=n
LOOPS={'TEETER','CLIFF_WAIT',*[k for k in MOVES if k.startswith('MENU_')]}
MARKERS={'TAUNT':{'LISTEN':20,'CHALLENGE':40,'READY':60},'ENTRY_START':{'PLANT':18,'PULSE':38},
         'MENU_LOSE':{'CLAP_1':14,'CLAP_2':35}}

def pose(r,k,t,n):
    f=2*pi*t/n
    home=neutral(r)
    if k.startswith('CLIFF'):
        catch=k=='CLIFF_CATCH'
        h=gate(t,0,n) if catch else 1
        sway=0 if catch else sin(f)
        # Left palm tracks the ledge. Give the free hand and trailing shoe different arcs.
        return body(r,hips=(.014+.018*sway,.014,.001-.012*sway),
            hands=((.007,-.497+.317*h,1.897+.319*h),(-.458,.33-.31*h,1.146-.113*h+.046*sway)),
            feet=((.246,-.156+.44*h,.218+.064*sway),(-.217,.42+.041*sway,.124)),
            yaw_=-.413,lean=.227-.122*h,look=-.353,bank=.118,toes=(.37,.9))
    if k.startswith('HURT'):
        _,side,strength=k.split('_')
        amount=int(strength)
        airborne=side=='AIR'
        end=descent(r,0) if airborne else home
        high=side=='HIGH'
        low=side=='LOW'
        flinch=body(r,hips=(.026*amount,.035*amount,-.146-(.061*amount if low else .017*amount)),
            lean=(.4+.135*amount if low else .246-.162*amount if high else .372+.095*amount),
            yaw_=-.57+.262*amount,bank=-.09*amount,look=-.178*amount if high else .115*amount,
            hands=((.454,-.437,1.588 if high else 1.055),(-.576,.114+.086*amount,1.26-.098*amount)),
            feet=((.244,-.286,.304),(-.24,.236,.391)) if airborne else GUARD)
        value=sequence(t,(0,blend(end,flinch,.54)),(2+amount,flinch),(n,end))
        return value if airborne else plant(r,value)
    if k.startswith('TEETER'):
        if k.endswith('START'):return blend(home,pose(r,'TEETER',0,58),gate(t,0,n))
        f=pi*(1-cos(f))*.50-.77
        return body(r,hips=(.065+.042*sin(f),-.121,-.18+.028*cos(f)),yaw_=-.263,
            lean=.597+.206*sin(f),look=.531,bank=.093*cos(f),
            hands=((.654,-.23-.236*cos(f),1.593+.172*sin(f)),(-.699,.143+.219*cos(f),1.331-.217*sin(f))),
            feet=(GUARD[0],(-.268,.456,.194+.06*sin(f))),toes=(0,.46))
    quiet=posture(r,'MENU_WAIT',0,52)
    def stage(hands,turn=-.183,look=-.11,lean=.076,drop=.085,bank=.018,face=-.03,wide=False):
        stance=GUARD if wide else ((.227,-.023,.058),(-.227,.183,.058))
        return body(r,hands=hands,feet=stance,hips=(-.033,.022,-drop),lean=lean,
                    look=look,bank=bank,yaw_=turn,face=face)
    left=(.428,-.143,1.01)
    right=(-.386,-.092,1.042)
    ear=(-.233,-.158,1.916)
    if k=='TAUNT':
        listen=stage(((.562,-.361,1.025),ear),.293,-.182,.184,.157,-.151,-.325,True)
        demand=stage(((.612,-.697,1.375),(-.286,-.189,1.867)),.094,-.243,.087,.127,-.23,-.51,True)
        wave=stage(((.19,-.886,1.531),(-.44,.152,1.245)),-.61,-.157,.224,.16,.096,.04,True)
        return sequence(t,(0,home),(6,blend(home,quiet,.61)),(16,listen),(23,listen),
                        (31,demand),(37,demand),(43,wave),(49,blend(wave,home,.132)),(60,home))
    if k.startswith('ENTRY'):
        brace=stage(((.468,-.593,.856),(-.478,-.456,.751)),-.31,.442,.692,.337,wide=True)
        hit=stage(((.193,-.423,1.506),(-.392,.18,1.173)),-.425,-.173,.086,.098,.124,.11,True)
        tall=stage(((.44,.081,1.083),(-.52,-.064,1.167)),-.103,-.214,.054,.087,wide=True)
        stare=stage(((.469,-.417,1.074),(-.501,-.191,1.116)),-.361,-.157,.175,.141,wide=True)
        if k=='ENTRY_END':return sequence(t,(0,stare),(11,blend(home,brace,.41)),(n,home))
        return sequence(t,(0,tall),(8,blend(tall,brace,.27)),(18,brace),(23,brace),(33,tall),
                        (38,hit),(44,tall),(49,hit),(60,tall),(72,blend(tall,stare,.38)),(90,stare))
    if k=='MENU_LOSE':
        # Reluctant clap. Hand centers meet, then the gaze drifts away.
        near=stage(((.134,-.418,1.348),(-.139,-.433,1.348)),.046,.191,.124,.096,face=.095)
        apart=stage(((.433,-.376,1.222),(-.394,-.391,1.267)),.095,.082,.101,face=-.206)
        sulk=stage((left,right),.196,.183,.077,.087,face=.482)
        return sequence(t,(0,sulk),(9,apart),(14,near),(17,near),(26,apart),(31,apart),
                        (35,near),(37,near),(44,apart),(n,sulk))
    if k=='MENU_VICTORY_1':
        lift=stage(((.455,-.156,2.363),(-.48,-.136,2.325)),.089,-.431,.02,.072)
        flex=stage(((.613,-.188,1.889),(-.604,-.164,1.816)),.22,-.247,-.116,.093,-.096,.166)
        cock=stage(((.305,-.286,1.204),(-.337,-.137,1.071)),-.29,.219,.372,.243)
        return sequence(t,(0,quiet),(9,cock),(17,lift),(25,flex),(31,lift),(40,flex),(45,flex),(50,lift),(59,cock),(n,quiet))
    if k=='MENU_VICTORY_2':
        point=stage(((.137,-.33,1.951),right),-.356,.046,.241,.13,face=.198)
        nod=stage(((.116,-.298,1.832),right),-.472,.254,.305,.165,face=.271)
        spread=stage(((.794,-.373,1.563),(-.827,-.313,1.435)),.041,-.236,-.084,.097,face=-.238)
        return sequence(t,(0,quiet),(11,point),(16,nod),(20,point),(25,nod),(36,spread),(45,spread),(54,nod),(58,point),(n,quiet))
    shout=stage(((.177,-.456,1.463),(-.373,.145,1.094)),-.423,-.14,.145,.158)
    punch=stage(((.523,-.326,1.218),(-.107,-.25,2.31)),.432,-.515,.023,.077,-.14,.252)
    return sequence(t,(0,quiet),(12,shout),(18,blend(quiet,shout,.346)),(24,shout),
                    (34,punch),(43,punch),(54,shout),(n,quiet))
