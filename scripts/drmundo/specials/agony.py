"""Belly slap, recoil and gleeful ignition. Grounded and airborne variants."""
def ignite(ctx,t,air):
    ease,path,arm,body,legs,rest=(ctx[k] for k in ('ease','path','arm','body','legs','rest'))
    tense=ease(t,(0,0),(4,1),(7,0))
    slap=ease(t,(4,0),(7,1),(10,0))
    flare=ease(t,(7,0),(12,1),(22,0))
    weight=ease(t,(0,0),(4,1),(15,1),(22,0))
    body(.060*tense+.092*slap,.05*slap-.035*flare,.26*slap-.19*flare,
         .21*tense-.35*slap+.09*flare,.32*slap-.29*flare,.1*tense,-.065*flare)
    arm('L',path(t,'L',(4,(1.24,-.20,1.39)),(7,(.09,-.57,1.06)),
        (9,(.25,-.48,1.18)),(13,(1.18,-.24,1.66)),(17,(1.14,-.12,1.27)),(22,rest['hand.L'])),
        (1,.5,-.26),-.62*slap-.29*flare,-.18*slap)
    arm('R',path(t,'R',(5,(-.90,-.36,1.07)),(7,(-.94,-.28,.91)),
        (12,(-1.02,.53,1.28)),(17,(-1.05,.12,1.08)),(22,rest['hand.R'])),
        (-1,.39,-.55),.38*flare,.32*flare)
    legs(air,.43*tense+.8*slap-.54*flare, .52*slap+.92*flare,.30*weight)
    return weight
