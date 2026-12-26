"""Softer windups, follow-throughs and selection on the supplied court takes."""
from scripts.rodman.finish import contact,show,timing
from scripts.rodman.finish.motion import body,blend,posture,neutral,gate

def attack(r,k,t,n):
    # Ease the upper-body changes on both sides of a contact. The end poses
    # still join the existing guard, running stride, low stance and fall.
    def sample(i):
        return contact.act(r,k,min(n,max(0,i)),n)
    if t==0 or t==n:return sample(t)
    # Fast back air should start turning out immediately rather than
    # twisting his chest towards the opponent first.
    def take(i):
        if k=='DASH_ATTACK':
            # Tuck the fist below his chin. Lead with the shoulder rather than
            # rolling a loose forearm across the face.
            shoulder=body(r,hands=((.419,.407,1.104),(-.26,-.496,1.036)),yaw_=.933,
                lean=.752,hips=(-.026,-.116,-.228),bank=-.193,look=.064,
                feet=((.172,-.363,.058),(-.186,.623,.197)),toes=(0,.641),
                poles=((.48,.46,-.6),(-.73,-.51,-.832)))
            return contact.sequence(max(i,0),(0,sample(0)),(3,sample(3)),(8,shoulder),
                        (10,shoulder),(14,sample(14)),(18,sample(18)),(n,sample(n)))
        if k in ('UAIR','UTILT','FTILT_HIGH') and i<=6:
            return contact.sequence(max(i,0),(0,sample(0)),(3,blend(sample(0),sample(3),.59)),(6,sample(6)))
        if k in {'BAIR','NAIR'} and i<=timing.HITS[k][0].start:
            at=timing.HITS[k][0].start
            middle=body(r,hips=(0,0,-.15),yaw_=-.78,lean=.237,bank=-.083,
                        hands=((.392,-.598,1.286),(-.538,.082,1.288)),
                        feet=((.233,-.327,.471),(-.212,.297,.283)),toes=(.38,.556))
            return contact.sequence(max(i,0),(0,sample(0)),(2,middle),(at,sample(at)))
        return sample(i)
    width=2
    q=take(t)
    center=blend(take(t-1),take(t+1),.5)
    outside=blend(take(t-width),take(t+width),.5)
    value=blend(blend(q,center,.54),outside,.29)
    return value if k in timing.LAND else contact.plant(r,value)

def select(r,k,t,n):
    # Fan out the jersey, knock the chest and look the next player in the eye.
    quiet=posture(r,'MENU_WAIT',0,52)
    def call(hands,turn,tilt,drop,look,bank):
        return body(r,hands=hands,yaw_=turn,hips=(-.035,.012,-drop),lean=tilt,
            look=look,face=.013,bank=bank,feet=((.227,-.023,.058),(-.227,.183,.058)))
    dip=call(((.349,-.331,1.008),(-.333,-.201,1.126)),-.314,.32,.209,.38,.057)
    wide=call(((.658,-.24,1.371),(-.757,-.231,1.61)),.063,-.042,.061,-.228,-.112)
    thump=call(((.526,-.247,1.264),(.064,-.321,1.495)),.257,.169,.123,-.079,-.056)
    nod=call(((.616,-.121,1.167),(-.052,-.276,1.567)),.057,.014,.071,.157,-.009)
    result=contact.sequence(min(t,n-t),(0,quiet),(11,dip),(26,wide),(29,wide),
                     (46,thump),(49,thump),(56,blend(thump,nod,.75)))
    return result if t in (0,n) else contact.plant(r,result)

def animate(save):
    for k in timing.HITS:save(k,timing.MOVES[k],False,attack,timing.MARKERS[k])
    save('MENU_SELECTED',112,True,select)
