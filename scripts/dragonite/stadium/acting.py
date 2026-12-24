"""Giant Dragonite. A relaxed swimmer until the moment a hit commits."""
from body import *
from functools import lru_cache
@lru_cache(None)
def soles(j):
    return np.vstack([pts for joint,pts,*_ in mesh() if joint==j])
D=pi/180
def ease(a,b,t):
    x=max(0,min(1,(t-a)/(b-a)))
    return x*x*(3-2*x)
def pose(s,t,n):
    u=t/n;q=2*pi*u
    def f(a,b,c,d):return ease(a,b,t)*(1-ease(c,d,t))
    def arc(a,b):return sin(pi*max(0,min(1,(t-a)/(b-a))))
    # Forward pitch, weight transfer, secondary head and tail motion.
    lean=5.;yaw=-7.;roll=0;lift=reach=0
    nod=1.;look=0;tilt=0
    wing=13.;fan=28.;tail=4.;sweep=2.
    arms=[[50.,53.],[55.,43.]]
    step=26.;stride=0.;tuck=0.;hop=0.;toe=0.;spring=0
    airborne=s.startswith(('AIR_JUMP','FALL','USP_')) or s.endswith('_AIR') or s in ('JUMP_F','JUMP_B','NAIR','FAIR','BAIR','UAIR','DAIR')
    if s=='IDLE':
        sniff=f(39,60,82,116)
        lift=11*sin(2*q);lean+=2*sin(2*q-.55)-6*sniff
        wing+=10*sin(2*q-.9)+13*sniff;fan+=8*sin(q)
        tail+=7*sin(q-.3);sweep+=8*sin(q)
        nod+=5*sin(2*q-1.5)-18*sniff+7*arc(67,82)
        look-=25*sniff;tilt+=11*sniff
        arms[0][0]-=10*sniff+3*sin(2*q)
    if s.startswith('WALK') or s in ('DASH','RUN','RUN_TURN','RUN_BRAKE','TURN'):
        fast=not s.startswith('WALK')
        k=q*(2 if not fast else 1);stride=sin(k)
        strength={'WALK_SLOW':.48,'WALK_MEDIUM':.68,'WALK_FAST':.88,'TURN':.26}.get(s,1)
        stop=s in ('RUN_TURN','RUN_BRAKE')
        if stop:strength*=1-ease(1,16,t)
        if s=='TURN':
            pivot=arc(0,n);look-=57*pivot;tail+=16*pivot
            roll-=8*pivot;wing+=24*pivot;sweep+=23*pivot
        elif s=='RUN_TURN':
            look-=36*arc(5,24);wing+=32*arc(4,25);sweep+=28*arc(0,n)
        stride*=strength
        lift=(15 if fast else 10)*strength*(1-cos(2*k))
        lean+=strength*(24 if fast else 9)
        if stop:
            lean-=16*arc(0,19);lift-=40*arc(0,20);look-=33*arc(1,21)
        wing+=strength*(24+29*sin(k-.4));fan+=32*strength
        yaw+=9*stride;roll+=4*stride;tail+=strength*(13-6*cos(k-.5))
        sweep+=11*stride;nod+=5*cos(2*k-1)
        for i,h in enumerate([1,-1]):
            arms[i]=[45-18*strength,45-54*h*stride-24*strength]
        step=19+99*stride;toe=18*stride
    if s.startswith('CROUCH') or s=='JUMP_SQUAT':
        crouch={'CROUCH_IDLE':1,'CROUCH_END':1-ease(0,n,t)}.get(s,ease(0,n,t))
        lift-=crouch*(131+4*sin(q));lean+=32*crouch;nod-=12*crouch
        tail+=crouch*21;wing+=crouch*24;fan-=14*crouch
        if s=='JUMP_SQUAT':wing+=36*crouch
    if airborne:
        tuck=1;toe=20;tail=18+7*sin(q);wing=15+14*sin(q);fan=55
        arms=[[27,28],[23,15]];lean=13;nod=4
    if s.startswith(('JUMP_','AIR_JUMP')):
        flap=s.startswith('AIR_');thrust=f(1,8,10,23);back=s.endswith('_B')
        wing=49-107*thrust+17*sin(2*q);fan=28+40*thrust
        lean+=(-9 if back else 14)*thrust;nod-=12*thrust
        tail-=17*arc(0,17);sweep+=14*sin(q);tuck=.98*arc(0,24)+.36
        arms=[[32+26*thrust,21],[24+26*thrust,6]]
        if not flap:wing-=15*arc(12,n)
    if s.startswith('FALL'):
        tired=s=='FALL_SPECIAL'
        lean+=-37 if tired else 0;nod+=61 if tired else 7
        fan+=10;wing=19+(9 if tired else 21)*sin(q)
        tail+=12;tilt+=5*cos(q);tuck=(1.35 if tired else .28)+.19*sin(q)
        arms=[[65,32],[66,28]] if tired else [[-9+9*sin(q),17],[4-9*sin(q),28]]
    if s.startswith('LANDING'):
        heavy=s in ('LANDING_SPECIAL','LANDING_HEAVY','LANDING_DAIR')
        c=f(-3,3,4,n);lift-=c*(113 if heavy else 72)
        lean+=c*(24 if heavy else 14);tail+=26*c
        if s=='LANDING_SPECIAL':
            sink=1-ease(0,6,t)
            lean-=41*sink;nod+=47*sink;tail+=41*sink
            roll+=6*arc(3,16);wing+=31*arc(5,17)
        if s=='LANDING_FAIR':lean+=26*(1-ease(0,6,t))
        if s=='LANDING_BAIR':look-=47*(1-ease(0,8,t))
        nod+=15*arc(1,n);wing+=28*arc(2,n);fan+=29*c
        arms=[[50-30*c,45],[52-30*c,39]]
        yaw+=dict(LANDING_BAIR=-37,LANDING_FAIR=22,LANDING_UAIR=-12).get(s,0)*c
    if s.startswith(('BEAM','RAGE')):
        big=s.startswith('BEAM');a=27 if big else 14
        gather=f(0,a-6,a-5,a);breath=f(a-5,a,a+(13 if big else 3),n-9)
        kick=arc(a,a+14);lean=5-20*gather+79*breath-1.5*kick
        yaw=-6*(1-breath);nod=-14*gather+33*breath+3*kick
        lift-=gather*38+breath*128;reach+=54*breath-44*kick
        wing=9+56*gather-25*breath+25*kick;fan=22+48*breath
        tail=7+23*breath-5*gather
        arms=[[43-26*gather,49-61*breath],[44-25*gather,47-68*breath]]
    # Rise upright, spread the paws, pitch the whole silhouette onto its
    # belly, absorb the impact, then push up. The tail stays behind the hips.
    slam=s.startswith('USP') or s in ('FALL_SPECIAL','LANDING_SPECIAL')
    flat=0.
    if slam:
        landing=s=='LANDING_SPECIAL'
        up=s.startswith('USP')
        load=f(0,4,4,8) if up else 0
        rise=f(4,9,12,18) if up else 0
        flat=ease(12,21,t) if up else 1-ease(6,19,t) if landing else 1
        impact=arc(0,6) if landing else 0
        push=arc(5,18) if landing else 0
        lean=5+26*load-15*rise+79*flat+6*impact
        yaw=-7+7*flat;roll=0
        lift=-108*load+16*rise-128*flat-15*impact-34*push
        reach=0
        wing=14+49*load-61*rise-100*flat+22*impact+15*push
        fan=29+27*rise-9*flat
        nod=1-31*rise+23*flat+22*impact-10*push
        look=0;tilt=0;tail=6+17*load+4*flat+16*impact
        sweep=2;toe=18*rise;tuck=.36*rise
        arms=[[50-68*rise-40*flat+42*impact+20*push,47-32*rise+13*flat],
              [55-67*rise-42*flat+39*impact+17*push,43-29*rise-42*flat]]
        if up:
            wing+=12*arc(16,27);tail+=9*arc(15,28)
        if s=='FALL_SPECIAL':
            wing+=7*sin(q);tail+=6*sin(q);nod+=3*sin(q)
    if s.startswith(('JAB','FTILT','FSMASH')) or s in ('GRAB','GRAB_PULL','HOLD','THROW_B','THROW_F'):
        grab=s in ('GRAB','GRAB_PULL','HOLD','THROW_B','THROW_F')
        smash=s.startswith('FSMASH')
        lead=0 if s in ('JAB_1','GRAB','GRAB_PULL','HOLD','THROW_F','THROW_B') or s.startswith('FTILT') else 1
        a=17 if smash else 10 if grab else 5 if s=='JAB_1' else 9
        load=f(0,a-4,a-3,a);strike=f(a-4,a,a+(7 if smash else 4),max(n-4,a+8))
        if grab and s!='GRAB':load=0;strike=1
        up=1 if s.endswith('HIGH') else -1 if s.endswith('LOW') else 0
        if 'MID' in s:up*=.5
        lean+=(23 if grab else 46 if smash else 39)*strike-13*load
        yaw+=(1 if lead==0 else -1)*(31*load-29*strike)
        if grab:yaw=0
        lift-=strike*(104-56*up);reach+=(138 if smash else 66)*strike
        wing+=32*load-10*strike;tail+=21*strike
        arms[lead]=[48-(2+31*up)*strike,46-55*load+47*strike]
        if grab:
            grip=strike if s=='GRAB' else 1
            arms=[[50-32*grip,53+29*grip],[55-38*grip,43+28*grip]]
            if s=='GRAB_PULL':lean-=10*ease(0,n,t)
            if s=='HOLD':lean=18+2*sin(q);nod=18+5*sin(q);lift=-63;reach=58
            if s.startswith('THROW'):
                back=s=='THROW_B';cast=f(9,21 if back else 19,23,n-4)
                lean+=9*arc(0,14)+(-61 if back else 17)*cast
                yaw-=57*cast if back else 0;wing+=46*cast;tail+=7*cast
                arms=[[18-(106 if back else 53)*cast,82]]*2
                lift+=80*cast
                release=ease(24,n,t);lean+=(5-lean)*release;reach*=1-release;lift*=1-release
                nod-=13*release
                arms=[[a+(50-a)*release,b+(48-b)*release] for a,b in arms]
        nod+=13*strike
    if s in ('UTILT','USMASH','UAIR'):
        a={'UTILT':9,'USMASH':13,'UAIR':7}[s];load=f(-1,a-4,a-3,a);hit=f(a-4,a,a+6,n-6)
        if s=='UTILT':
            # A reaching scoop with one paw. Load under the victim, then lift.
            load=f(0,6,9,13);hit=f(9,13,15,n-6)
            lean+=42*load+9*hit;lift+=23*hit-102*load;reach+=60*load+55*hit
            yaw-=28*hit;nod-=33*hit;wing+=29*load+21*hit
            tail+=24*hit
            arms=[[52-22*hit,48-51*hit],[48-102*hit,46+40*load+43*hit]]
        elif s=='USMASH':
            # Stay low through first contact, then drive the horn upward.
            load=f(0,9,13,17);hit=f(13,17,19,n-6)
            lean+=48*load-15*hit;lift+=60*hit-119*load;reach+=70*load+40*hit
            nod+=10*load-49*hit;wing+=52*load-58*hit;tail+=30*load
            arms=[[47+15*load-18*hit,42+40*load-65*hit]]*2
        else:
            # Ball up, then open the wings and clap both paws overhead.
            lean+=17*load-11*hit;nod-=58*hit;wing+=54*hit
            fan-=44*hit;tuck+=1.1*hit;tail+=48*hit
            arms=[[42-123*hit,49+40*hit],[45-124*hit,41+42*hit]]
    if s in ('DTILT','DSMASH','DASH_ATTACK'):
        dash=s=='DASH_ATTACK';spin=s=='DSMASH'
        a=15 if spin else 8;hit=f(0,a,a+8,n-3)
        if spin:hit=f(0,13,37,52)
        lean+=hit*(53 if dash else 43);lift-=126*hit;reach+=105*hit
        wing+=30*hit;tail+=38*hit;nod-=18*hit
        arms=[[49-18*hit,51+35*hit],[44-11*hit,45+29*hit]]
        if spin:
            yaw+=360*ease(19,34,t);sweep+=18*hit-39*arc(27,40)
            tail-=17*hit
    if s in ('NAIR','FAIR','BAIR','DAIR'):
        h=f(1,9,20,n-7);wing+=45*arc(1,13)-30*h
        if s=='FAIR':lean+=49*h;arms=[[-31,83],[12,54]];nod-=15*h;reach+=58*h
        if s=='BAIR':look-=72*h;sweep+=40*h;tail-=27*h;lean+=29*h;reach-=70*h
        if s=='NAIR':lean-=29*h;tuck+=.68*h;arms=[[-23,23],[-16,32]];yaw+=23*sin(q)
        if s=='DAIR':lean-=21*h;nod+=47*h;tuck=2.1*arc(0,11)-1.0*f(8,13,26,37)
        tail+=17*h if s!='BAIR' else 0
    if s.startswith('MENU') or s in ('TAUNT','ENTRANCE_ARRIVE','ENTRANCE_SETTLE'):
        joy=s=='MENU_SELECTED'
        if joy:
            # Friendly two-paw wave, then delighted full-body bounce.
            c=f(0,n*.2,n*.66,n*.94)
            lean-=12*c;look+=12*c;roll+=9*c;tilt-=14*c
            wing+=25*c*sin(3*q);fan+=29*c;tail+=16*c
            arms[0]=[50-c*(114+23*sin(4*q)),43-28*c]
            arms[1]=[51-55*c,49+18*c]
            hop=66*c*abs(sin(2*q));lift+=hop
        elif s=='TAUNT':
            # Throw back the head, unfurl the wings, then settle with a shake.
            up=f(7,23,34,56)
            lean+=14*arc(0,14)-18*up;nod+=20*arc(0,14)-39*up
            look-=28*up;tail+=24*up;wing+=up*(25+27*sin(q*3));fan+=51*up
            arms=[[50-73*up,50-44*up],[52-72*up,50-33*up]]
            lift+=27*up-44*arc(0,15);tilt+=11*arc(37,51)
        elif s=='MENU_VICTORY_1':
            # Two pleased belly pats, then a flight salute.
            pat=f(3,13,49,63);salute=f(54,74,95,119)
            lean-=11*pat;nod+=36*pat-27*salute;tilt+=11*salute
            arms=[[51+3*pat-105*salute,47+pat*(46-21*cos(q*6))],[53-25*salute,52+31*pat]]
            wing+=17*sin(q*2)+31*salute;tail+=21*salute
            hop=110*arc(58,93);lift=hop-57*arc(91,110)
        elif s=='MENU_LOSE':
            lean+=18;nod+=23+6*sin(q);tail+=13;wing-=19
            arms=[[24,97+31*sin(2*q)]]*2;lift-=51
        elif s=='MENU_VICTORY_2':
            yaw+=360*ease(7,86,t);hop=165*arc(7,86);lift+=hop-77*arc(86,106)
            nod-=25*arc(7,81);wing+=53*sin(q*4);arms=[[-12,13]]*2
            sweep+=360*ease(7,86,t)
        elif s=='ENTRANCE_ARRIVE':
            wing=14+49*sin(q*3);lean+=19*arc(0,n);fan+=34;tail+=22
            arms=[[9,26],[18,23]]
        else:
            bend=arc(0,n);lift-=86*bend;nod+=19*bend;wing+=39*bend;tail+=20*bend
    if s=='USP_GROUND' and t<7:
        airborne=False
        step=23
        lift*=1-ease(4,7,t)
        hop=22*ease(4,7,t)
    if not airborne and not slam:
        # Keep the lowest belly vertex above the stage in deep lunges.
        lift=max(lift,321*cos(lean*D)+146*abs(sin(lean*D))-398)
    p=xyz.copy();rot=[np.eye(3) for _ in range(26)]
    def child(j,m):
        a=parent[j];rot[j]=m;p[j]=p[a]+rot[a]@(xyz[j]-xyz[a])
    p[1]+=[0,lift,reach]
    chest=ry(yaw*D)@rx(lean*D)@rz(roll*D)
    child(2,chest);child(7,chest)
    head_yaw=yaw if s in ('DSMASH','MENU_VICTORY_2') else .6*yaw
    child(8,ry((look+head_yaw)*D)@rx(nod*D)@rz(tilt*D))
    for i,(j,sign) in enumerate([(3,1),(9,-1)]):
        child(j,chest@ry(-sign*fan*D)@rx(wing*D))
        drop,forward=arms[i]
        arm=ry(-sign*forward*D)@rz(-sign*drop*D)
        if s in ('DSMASH','MENU_VICTORY_2'):
            arm=ry((yaw+7)*D)@arm
        child(j+1,arm);p[j+1]=p[2]+chest@(xyz[j+1]-xyz[2])
        child(j+2,arm);child(j+3,arm)
    child(13,rot[12])
    child(14,np.eye(3))
    if s.startswith('BEAM'):
        scale=.001+.998*f(25,27,40,43)
        rot[14]=rz(.29*sin(1.58*t))*scale
        p[14]=p[8]+rot[8]@(tip-xyz[8])
    if s=='DSMASH':
        spin=360*ease(19,34,t)
        # Sweep the tail behind the hips through both active windows.
        sweep+=spin
    if s.startswith('RAGE'):
        scale=.001+.999*f(11,15,20,24)
        rot[14]=rz(.41*sin(1.25*t))*scale
        p[14]=p[8]+rot[8]@(tip-xyz[8])
    child(15,ry(sweep*D)@rx(tail*D))
    p[15]=p[2]+chest@(xyz[15]-xyz[2])
    for j,h in [(16,1),(21,-1)]:
        # Solve from the planted ankle up. Rigid feet never outrun the shin.
        ankle=j+3
        leg=rx((-step*.31*h-12*tuck)*D)
        foot=rx((toe*h if not airborne else toe)*D)
        if airborne:
            leg=rx((19*tuck+h*7+toe*.32)*D)
            anchor=p[1]+xyz[j]-xyz[1]+[0,24*tuck,0]
            pos=anchor+leg@(xyz[ankle]-xyz[j])
            if s=='DAIR':
                stomp=f(7,13,26,40)
                pos[1]-=38*stomp;foot=rx((20-28*stomp)*D)
        else:
            heel=max(0,h*stride)
            pos=xyz[ankle]+[0,hop+heel*83,h*step+.55*reach]
            foot=rx((toe*h*heel)*D)
            if lift<0:
                pos[0]+=h*min(39,-lift*.28)
                leg=rx((-step*.27*h-lift*.28)*D)
        if slam:
            # Back legs trail in line with the belly, then plant to stand up.
            m=rx(lean*D)
            hip=p[2]+m@(xyz[j]-xyz[2])
            flying=rx((lean+14)*D)
            target=hip+flying@(xyz[ankle]-xyz[j])
            pos=pos*(1-flat)+target*flat
            leg=rx(((19*tuck+h*7+toe*.32 if airborne else -step*.31*h)*(1-flat)+(lean+14)*flat)*D)
            fold=1-ease(4,12,t) if s=='LANDING_SPECIAL' else flat
            foot=rx((toe*(1-fold)+fold*153)*D)
            if s=='LANDING_SPECIAL':
                # Solve toe contact from the Stadium foot, not the ankle.
                bottom=min((foot@(v-xyz[ankle]))[1] for v in soles(ankle))
                pos[1]=max(pos[1],1-bottom)
        if s=='MENU_VICTORY_2':
            twirl=ry((yaw+7)*D)
            pos=twirl@pos
            leg=twirl@leg;foot=twirl@foot
        p[j]=pos-leg@(xyz[ankle]-xyz[j]);rot[j]=leg
        child(j+1,leg)
        if j==21:p[20]=p[21]
        rot[j+2]=rot[ankle]=foot
        p[j+2]=p[ankle]=pos
    return np.concatenate([np.stack(rot)@R,p[:,:,None]],axis=2)
