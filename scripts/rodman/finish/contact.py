"""Key poses on the rebound bind. Start, load, contact, follow-through and release."""
from mathutils import Vector as V
from .motion import aim, body, GUARD, neutral, descent, sprint, blend, gate, posture
from .timing import HITS, LAND, MARKERS, MOVES

def sequence(t,*keys):
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if t<=b:return blend(x,y,gate(t,a,b))
    return keys[-1][1]

def plant(r,pose):
    # Blending two knee bends on their own can drive the ankle underground.
    # Solve the two links again at the swept limit of the tilted outsole.
    d,q=pose
    for i,side in enumerate(('.L','.R')):
        a,b,c=['thigh'+side,'shin'+side,'foot'+side]
        x,y=r[b]-r[a],r[c]-r[b]
        origin=r['pelvis']+d+q['pelvis']@(r[a]-r['pelvis'])
        ankle=origin+q[a]@x+q[b]@y
        shoe=q[c]
        minimum=min((shoe@V((0,j,-.058))).z for j in (-.219,.093))
        if ankle.z+minimum<-.0001:
            ankle.z=-minimum
            q[a],q[b]=aim(origin,ankle,V((.32*(-1 if i else 1),-1,0)),x,y,q['pelvis'])
    return d,q

def pose(r,k,t,n):
    value=act(r,k,t,n)
    return value if k in LAND or t==0 or t==n else plant(r,value)

def act(r,k,t,n):
    home=neutral(r)
    air=descent(r,0)
    def p(hands,twist=-.4,tilt=.32,down=.18,reach=.0,side=.0,feet=GUARD,toes=(0,0),**kw):
        return body(r,hips=(side,-reach,-down),yaw_=twist,lean=tilt,hands=hands,
                    feet=feet,toes=toes,**kw)
    low=posture(r,'CROUCH',1,1)
    if k.startswith('LANDING_'):
        side,reach,bend,drop={'NAIR':(0,0,.42,.225),'FAIR':(-.098,.04,.63,.332),
           'BAIR':(.065,-.07,.31,.268),'UAIR':(.018,.025,.29,.243),'DAIR':(-.052,0,.65,.355)}[k[8:]]
        brace=p(((.55,-.49,1.31-drop),(-.49,-.18,.87-drop/2)),-.36+side*4,bend,drop,reach,side)
        return sequence(t,(0,blend(home,brace,.54)),(3,brace),(n,home))
    if k.startswith(('GRAB','THROW')):
        catch=p(((.25,-.776,1.159),(-.092,-.788,.846)),.263,.686,.324,.045)
        hold=p(((.293,-.653,1.31),(-.094,-.659,1.157)),-.29,.19,.252,-.047)
        if k=='GRAB':
            return sequence(t,(0,home),(3,blend(home,low,.5)),(7,catch),(10,catch),(n,home))
        if k=='GRAB_PULL':
            return sequence(t,(0,catch),(10,p(((.335,-.53,1.28),(-.135,-.565,1.14)),-.48,.07,.217,-.08)),(n,hold))
        if k=='THROW_F':
            # Load both hands then shove from the chest.
            load=p(((.19,-.538,1.246),(-.135,-.551,1.045)),-.46,.18,.337,-.102)
            hit=p(((.235,-.98,1.446),(-.045,-1.16,1.46)),.355,.41,.162,.108)
            carry=p(((.455,-.867,1.274),(-.061,-1.17,1.303)),.549,.613,.214,.12)
            return sequence(t,(0,hold),(8,load),(10,load),(16,hit),(20,carry),(n,home))
        # Escort the other player around the outside hip. No flip of the actor's root.
        load=p(((.24,-.761,1.224),(-.177,-.674,1.116)),-.25,.392,.307,.06)
        hip=p(((.373,-.558,1.425),(-.809,-.16,1.346)),-.97,.22,.243,-.01,face=-.88)
        flip=p(((.523,-.178,1.468),(-.312,.761,1.621)),-1.26,-.25,.129,-.106,
               bank=.14,pelvis=-.52,face=-1.53)
        finish=p(((.383,-.355,1.112),(-.511,.62,1.156)),-.95,-.152,.204,-.112,face=-1.58)
        return sequence(t,(0,hold),(7,load),(12,hip),(18,flip),(24,finish),(n,home))
    front=(.312,-.456,1.324)
    high=(.157,-.322,2.34)
    tail=(-.545,.324,1.115)
    left=(.56,-.534,1.479)
    coil=p((front,tail),-.833,.32,.225,-.062)
    begin=home
    end=home
    start,stop=HITS[k][0][:2]
    if k.startswith('FTILT'):
        h={'FTILT_HIGH':1.774,'FTILT':1.282,'FTILT_LOW':.867}[k]
        lift=h-1.28
        coil=p((front,(-.528,.123,h+.152)),-.668,.258,.202,-.045)
        hit=p(((.41,-.163,1.212),(-.225,-1.073,h+.09)),.382,.391-lift*.51,.193,.067,look=-lift*.456)
        follow=p(((.441,-.089,1.181),(.292,-1.051,h-.113)),.854,.474-lift*.41,.213,.074)
    elif k=='UTILT':
        coil=p(((.36,-.623,1.062),tail),-.19,.476,.263)
        hit=p(((.185,-.78,1.047),tail),-.48,.482,.26,.06,look=-.335)
        tip=p(((.285,-.644,2.09),tail),-.48,.123,.112,.038,look=-.565)
        follow=p(((.288,.167,2.248),(-.486,-.301,1.18)),-.39,-.275,.112,-.017,look=-.604)
        return sequence(t,(0,home),(3,coil),(6,hit),(9,tip),(12,follow),(16,blend(follow,home,.22)),(n,home))
    elif k in ('DTILT','DSMASH'):
        split=k=='DSMASH'
        begin=low if not split else home
        coil=p(((.49,-.258,1.36),(-.334,-.373,1.11)),-.244,.386,.326,-.091,
               feet=((.246,-.134,.172),GUARD[1]))
        hit=p(((.533,-.625,1.116),(-.557,.374,.92)),-.651,.162,.347,.056,-.065,
              feet=((.102,-.973,.128),GUARD[1]),toes=(.023,0),look=.187)
        follow=p(((.28,-.546,1.234),tail),-.571,.13,.323,.035,feet=((.251,-.867,.108),GUARD[1]))
        if split:
            plant=p((left,(-.617,-.167,1.17)),.16,.544,.31,.03,.124)
            rear=p(((.217,-.854,1.086),(-.537,.463,.867)),-.18,.824,.316,-.064,.108,
                   feet=(GUARD[0],(-.168,.941,.16)),toes=(0,.47),face=-.89)
            return sequence(t,(0,home),(8,coil),(12,hit),(15,follow),(19,plant),(23,rear),
                            (26,rear),(33,low),(n,home))
        end=low
    elif k=='DASH_ATTACK':
        begin=sprint(r,0)
        coil=p((left,(-.193,-.456,1.258)),.149,.696,.253,.092,
               feet=((.21,-.267,.137),(-.147,.436,.244)),toes=(.14,.79))
        hit=p(((.358,.34,1.015),(-.053,-.60,1.492)),1.064,.799,.216,.114,-.04,
              feet=((.172,-.363,.058),(-.186,.623,.197)),toes=(0,.641),bank=-.261)
        follow=p(((.462,.263,1.184),(-.031,-.925,1.201)),.741,.682,.312,.075)
    elif k=='FSMASH':
        coil=p(((.266,-.386,1.295),(-.248,-.315,1.305)),-.493,.116,.272,-.109)
        hit=p(((.234,-1.109,1.307),(-.156,-1.118,1.33)),.149,.539,.178,.149)
        follow=p(((.389,-1.033,1.158),(-.068,-1.048,1.159)),.31,.68,.244,.118)
    elif k=='USMASH':
        coil=p(((.451,-.514,.895),(-.427,-.388,.738)),-.386,.47,.336,-.052)
        hit=p(((.247,-.377,2.282),(-.291,-.391,2.169)),-.142,.176,.063,.03,look=-.527)
        follow=p(((.12,-.127,2.345),(-.112,-.128,2.331)),.09,-.074,.068,-.013,look=-.692)
        catch=p(((.212,-.675,1.06),(-.228,-.648,1.113)),-.26,.47,.327,.037,look=-.156)
        return sequence(t,(0,home),(8,coil),(12,catch),(15,hit),(18,follow),(22,blend(follow,home,.13)),(31,low),(n,home))
    else:
        begin=end=air
        split=((.204,-.364,.56),(-.197,.356,.225))
        def fly(hands,twist,tilt,feet=split,**kw):
            return p(hands,twist,tilt,.088,feet=feet,toes=(.418,.629),**kw)
        coil=fly((front,(-.279,-.318,1.725)),-.658,.289)
        if k=='NAIR':
            hit=fly(((.322,-.724,1.549),(-.266,.719,1.457)),-1.268,.135,bank=-.17)
            follow=fly(((.368,-.781,1.291),(-.197,.733,1.662)),-1.57,.12,
                       ((.245,-.243,.253),(-.214,.33,.5)))
        elif k=='FAIR':
            coil=fly((left,(-.46,.174,2.143)),-.731,-.259,look=.033)
            hit=fly(((.573,.121,1.526),(-.13,-1.137,1.486)),.49,.483,look=.283)
            follow=fly(((.441,.259,1.389),(.066,-.831,.671)),.762,.921,
                       ((.207,-.182,.338),(-.181,.594,.448)),look=.607)
        elif k=='BAIR':
            coil=fly((left,(-.234,-.445,1.266)),.343,.28,face=-.382)
            hit=fly((front,(-.128,.986,1.442)),-1.142,-.394,face=-1.321,bank=.203)
            follow=fly(((.485,-.477,1.338),(-.48,.87,1.168)),-1.336,-.44,face=-1.193)
        elif k=='UAIR':
            hit=fly((high,tail),-.448,.091,look=-.678)
            follow=fly(((.462,.287,2.176),(-.324,-.186,1.374)),-.596,-.202,look=-.523)
        else:
            coil=fly((high,(-.434,-.269,1.812)),-.07,.179,((.224,-.49,.696),(-.258,-.521,.614)),look=.42)
            hit=fly((left,(-.564,.116,1.479)),.035,.358,((.211,-.358,.534),(-.058,-.11,-.143)),look=.563)
            follow=fly(((.634,-.31,1.244),tail),.236,.483,((.172,.227,.332),(-.108,-.367,-.084)),look=.505)
    load=max(2,start-4)
    return sequence(t,(0,begin),(load,coil),(start,hit),(stop-1,follow),
                    (stop+3,blend(follow,end,.18)),(n,end))
