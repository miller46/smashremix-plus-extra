"""Kinetic poses for punches, launches, holds and round transitions."""
from math import sin,pi,tau
from acting import GUARD,REAR,LEAD,LOW,FLOAT,WIDE,OVER,tween,ease,envelope


def performance(actor,k,t,n,marks):
    def beat(start,top,end,stop):
        return envelope(t,start,top,end,stop)
    def stage(hands,weight,**kw):
        defaults=dict(height=382,reach=0,lean=.42,yaw=-.46,head=.055,look=-.18,shift=0,bank=0)
        for name,val in kw.items():
            defaults[name]+=(val-defaults[name])*weight
        return actor.frame(hands=tuple(tween(a,b,weight) for a,b in zip(GUARD,hands)),**defaults)

    if k.startswith(('MENU_','ENTRY_')) or k=='TAUNT':
        if k=='MENU_LOSE':
            b=sin(tau*t/n)
            return actor.frame(hands=((47,-200+9*b,57),(72,-194,11)),height=319+5*b,
                lean=.80+.04*b,yaw=-.08,head=.94+.08*b,look=.08,bank=-.085)
        if k=='ENTRY_END':
            return stage(((65,-176,-11),(82,-136,-38)),ease(1-t/n),height=350,lean=.68,head=.19,yaw=.05)
        if k=='ENTRY_START':
            crouch=1-ease((t-9)/20)
            roar=beat(15,33,45,77)
            h=tuple(tween(tween(a,b,crouch),w,roar) for a,b,w in zip(
                     ((65,-176,-11),(82,-136,-38)),LOW,WIDE))
            return actor.frame(hands=h,height=350-103*crouch+65*roar,lean=.68+.33*crouch-.85*roar,
                  yaw=.05-.39*crouch,head=.19+.62*crouch-.65*roar,reach=-33*crouch)
        if k=='MENU_VICTORY_1':
            b=beat(0,14,15,26)
            high=beat(13,30,73,109)
            return stage(((103,-145,-75),(-8,210,69)),high,lean=-.16,head=-.6,yaw=.34,
                         height=419,bank=.16) if t>=26 else actor.frame(
                         hands=(tween(LEAD,(103,-145,-75),high),tween(tween(REAR,LOW[1],b),(-8,210,69),high)),
                         lean=.42+.45*b-.58*high,head=.055+.26*b-.655*high,
                         height=382-80*b+37*high,yaw=-.46+.8*high,bank=.16*high)
        if k=='MENU_VICTORY_2':
            lift=beat(0,19,32,40)
            plant=beat(32,40,49,80)
            rise=beat(52,72,94,117)
            return actor.frame(height=382+31*lift-142*plant+29*rise,lean=.42-.63*lift+.54*plant-.56*rise,
                yaw=-.46+.38*(plant+rise),head=.055-.37*lift+.42*plant-.33*rise,
                hands=tuple(tween(tween(tween(a,b,lift),c,plant),d,rise)
                      for a,b,c,d in zip(GUARD,OVER,LOW,((133,79,72),(139,95,63)))))
        # Knuckles to sternum, alternating sides, then spread the shoulders.
        short=k=='TAUNT'
        time=t if short else t*.5
        a=envelope(time,2,11,13,20)
        b=envelope(time,13,20,22,29)
        roar=envelope(time,21,32,40,58)
        return actor.frame(hands=(tween(tween(LEAD,(-69,11,146),a),WIDE[0],roar),
                        tween(tween(REAR,(-76,8,145),b),WIDE[1],roar)),
            yaw=-.46+.42*(roar+b)-.19*a,bank=.05*(a-b),lean=.42+.13*(a+b)-.66*roar,
            head=.055+.14*(a+b)-.55*roar,height=382+25*roar-36*(a+b))
    if k.startswith(('GRAB','THROW')):
        snatch=((33,-92,167),(-54,-118,181))
        hold=((14,-58,186),(-54,-71,205))
        if k=='GRAB':
            return stage(snatch,beat(0,7,10,n),height=310,reach=52,lean=.64,yaw=.53,head=.14)
        if k=='GRAB_PULL':
            w=ease(t/n)
            return actor.frame(hands=tuple(tween(a,b,w) for a,b in zip(snatch,hold)),
                height=310+41*w,reach=52-10*w,lean=.64-.25*w,yaw=.53+.03*w,head=.14-.1*w)
        back=k=='THROW_B'
        release=marks['RELEASE']
        lift=beat(0,release-5,release-4,release+3)
        toss=beat(release-6,release,release+3,n-4)
        finish=ease((t-release-2)/(n-release-2))
        high=((31,117,172),(-41,156,156))
        fling=((113,52,-108),(-24,115,-186)) if back else ((49,-88,172),(-17,-53,215))
        wrists=[tween(tween(tween(h,u,lift),r,toss),d,finish)
            for h,u,r,d in zip(hold,high,fling,GUARD)]
        if back:
            x,y,z=wrists[1]
            wrists[1]=(x+110*sin(pi*finish),y,z)
        return actor.frame(hands=wrists,
            height=351+56*lift-28*toss+31*finish,lean=.39-.51*lift+(-.65 if back else .39)*toss+.03*finish,
            reach=42+(-74 if back else 23)*toss-42*finish,head=.04-.38*lift+(-.26 if back else .17)*toss,
            yaw=.56+(-1.36 if back else .13)*toss-1.02*finish,look=-.18-.91*toss if back else -.18)
    on,off=marks['HIT_ON'],marks['HIT_OFF']
    if k=='JAB_1':
        n=marks['COMBO_ON']
    load=beat(0,max(1,on-4),max(1,on-3),on+1)
    if k=='JAB_1':
        load*=.21
    hit=beat(max(0,on-5),on,off-2,n-4)
    press=beat(0,on,off,n)
    follow=beat(on,off+1,off+2,n)
    if k in ('NAIR','FAIR','BAIR','UAIR','DAIR'):
        # Cross-body clothesline, hammer, reverse elbow, double lift, falling fists.
        hands,yaw,lean,chin,tuck={
            'NAIR':(((5,-97,198),(23,-68,-201)),-.38,.32,.04,.54),
            'FAIR':(((-27,-111,183),(-24,-125,171)),.10,.86,.49,.72),
            'BAIR':(((32,-93,155),(38,-14,-217)),-.78,.06,-.04,.38),
            'UAIR':(((-37,205,65),(-23,192,88)),.08,-.25,-.80,.64),
            'DAIR':(LOW,.07,1.08,.95,.98)}[k]
        wound=OVER if k in ('DAIR','FAIR') else GUARD
        return actor.frame(air=1,hands=tuple(tween(tween(a,b,load),c,hit) for a,b,c in zip(FLOAT,wound,hands)),
            lean=.42-.33*load+(lean-.42)*press+.08*follow,head=.055+(chin-.055)*press,
            yaw=-.46+(yaw+.46)*press,look=-.18-(1.07*press if k=='BAIR' else 0),
            bank=.16*hit*(-1 if k=='BAIR' else 1),tuck=tuck*press)
    if k=='DSMASH':
        second=beat(17,24,27,n-5)
        first=beat(7,12,15,23)
        return actor.frame(height=382-133*press,reach=42*(first-second),lean=.42+.44*first-.65*second,
            head=.055+.29*press,look=-.18-1.02*second,yaw=-.46-.41*first+.21*second,
            hands=(tween(tween(LEAD,(65,44,114),load),(33,-169,141),first),
                   tween(tween(REAR,(79,-95,145),first),(-28,-159,-152),second)))
    # Strike targets include the closer forearm. Load with the opposite hip,
    # drive past the target, sink on the whiff, then draw back to the low guard.
    if k.startswith('FTILT'):
        rise={'FTILT_HIGH':-20,'FTILT':-93,'FTILT_LOW':-146}[k]
        active,hand,twist,lean,sink,step=1,(-18,rise,217),-.82,.58,59,47
    else:
        active,hand,twist,lean,sink,step={
            'JAB_1':(1,(-25,-109,193),-.69,.49,41,31),
            'JAB_2':(-1,(-31,-99,204),.62,.56,60,40),
            'UTILT':(-1,(-28,153,154),.53,.02,2,23),
            'DTILT':(1,(21,-177,122),-.73,.95,135,45),
            'FSMASH':(-1,(-37,-60,211),.81,.71,56,71),
            'USMASH':(0,(-48,179,113),.04,-.18,-25,48),
            'DASH_ATTACK':(-1,(43,-94,178),.75,.91,73,69)}[k]
    high=k in ('USMASH','UTILT')
    if high:
        # Catch at knee height before carrying a short fighter up. Delay the
        # shoulder uncoil so the first live tick still has a low fist.
        load=beat(0,on-3,on-1,on+3)
        hit=beat(on-1,on+3,off,n-4)
        press=beat(on-3,on+3,off,n)
    strike=[]
    for s,q in zip((1,-1),GUARD):
        if s==active or active==0:
            chamber=(-32,-182,112) if high else (82,-93,-73)
            goal=tween(hand,(hand[0],hand[1]-29,hand[2]-17),follow)
        else:
            chamber=(53,-85,154)
            goal=(101,-126,-91 if 'SMASH' in k or k=='DASH_ATTACK' else 42)
        strike.append(tween(tween(q,chamber,load),goal,hit))
    return actor.frame(hands=strike,yaw=-.46+.45*active*load+(twist+.46)*press,
              height=382-sink*press-(83 if high else 25)*load-18*follow,
              lean=.42+(.35 if high else -.19)*load+(lean-.42)*press+.08*follow,
              head=.055+(-.51 if high else .16)*press,bank=-.115*active*hit,reach=step*press-38*load)
