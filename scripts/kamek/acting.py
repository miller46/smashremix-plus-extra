"""Pose direction in model space. Each frame preserves the wand's grip and length."""
from body import *
from math import atan2,hypot
D=pi/180
def ease(a,b,t):
    u=max(0,min(1,(t-a)/(b-a)))
    return u*u*(3-2*u)
def beat(t,a,b,c,d):
    return ease(a,b,t)*(1-ease(c,d,t))
def mix(a,b,u):return a+(b-a)*u
def direction(i,d):
    # minimal rotation carrying an arm to the desired direction
    a=xyz[i+2]-xyz[i];b=np.array(d,dtype=float)
    a/=np.linalg.norm(a);b/=np.linalg.norm(b)
    x,y,z=np.cross(a,b)
    K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+K+K@K/(1+a@b)
v=tip-xyz[12]
upright=rx(-atan2(v[2],hypot(v[0],v[1])))@rz(atan2(v[0],v[1]))
from functools import lru_cache
@lru_cache(None)
def sole(j):
    return np.unique(np.vstack([v for k,v,*_ in mesh() if k==j]),axis=0)-xyz[j]

def pose(slot,t,n):
    s=slot; u=t/n; phase=u*2*pi
    wave=sin(phase);pulse=sin(phase*2)
    f=lambda a,b,c,d:beat(t,a,b,c,d)
    L=np.array([1.4,-1.2,4.]);A=np.array([-2.,-1.55,4.])
    # pitch is a bow toward the opponent. Yaw brings the glasses into profile.
    lean,yaw,roll,lift,reach=1,5,0,0,0
    nod,look,cant=2,-24,-3
    wand=33.;twist=0
    step=kick=toe=spread=0.
    if s=='IDLE':
        # Scowl over the frames, push them back up, then give the wand a flick.
        peer=f(29,52,68,94);adjust=f(51,66,73,92);flick=f(83,94,96,113)
        lean+=1.4*pulse+5*peer;lift=.09*pulse-.16*peer
        nod+=1.8*wave+15*peer-9*adjust-6*flick
        look+=19*peer-12*flick;cant+=3*wave+9*peer-11*adjust
        yaw-=7*peer;roll+=4*peer-3*flick
        L=mix(L,np.array([-.85,3.45,3.5]),adjust)
        L[1]+=wave*.28
        A+=np.array([-.4,-.5,-.15])*peer+np.array([-1.2,1.25,.4])*flick
        A[1]+=.38*wave
        wand+=4*wave+10*peer-33*flick+10*f(94,104,105,120)
        twist-=29+8*flick;wand+=9-8*peer
    if s.startswith('WALK') or s in ('RUN','DASH','RUN_TURN','RUN_BRAKE'):
        run=not s.startswith('WALK')
        q=phase*(2 if s.startswith('WALK') or s=='DASH' else 1)
        speed=1. if s in ('RUN','DASH') else .62
        stride=sin(q);rush=1 if run else .22
        if s in ('RUN_BRAKE','RUN_TURN'):
            rush=1-ease(0,13,t);stride=cos(phase)*rush
            lean-=4.5*sin(pi*u);wand+=32*sin(pi*u);spread=sin(pi*u)
            nod-=5*sin(pi*u)
            if s=='RUN_TURN':
                # Pull the rear heel under the flared hem as his head leads the turn.
                yaw-=33*sin(phase);look-=60*sin(phase)
                lean+=3*sin(pi*u);spread*=.38
        step=1.68*speed*stride;kick=.52*speed*cos(q);toe=6*speed*stride
        settle=(rush if s in ('RUN_BRAKE','RUN_TURN') else 1.)
        kick*=settle;toe*=settle
        lift=(.26*cos(q)**2*speed+.30*rush)*settle;roll=3*stride;nod-=5*rush
        cant+=3.5*stride;nod+=2.8*sin(2*q-.45)*settle
        twist+=9*sin(q-.5)*settle;wand+=4*sin(q-.8)*settle
        lean+=12*rush;yaw+=10*stride;look+=5*stride;wand+=20*rush+14*stride
        A+=np.array([0,1,-2.4])*stride*speed;L[1]-=1.2*stride;L[2]+=1.8*stride
    if s=='TURN':
        look-=55*sin(phase);yaw-=36*sin(phase);roll=4*wave;step=-1.4*wave;wand-=12*wave
    crouch=0
    if s.startswith('CROUCH'):
        crouch={'CROUCH':ease(0,n,t),'CROUCH_IDLE':1+.04*wave,'CROUCH_END':1-ease(0,n,t)}[s]
    if s=='JUMP_SQUAT':crouch=.72*sin(pi*u)
    if s.startswith('LANDING'):
        crouch=(.65 if s=='LANDING_LIGHT' else .96)*f(-2,3,4,n)
        wand+=18*(1-u)
    lean+=18*crouch;lift-=.44*crouch;nod+=19*crouch;spread+=1.25*crouch
    wand+=19*crouch;A[1]+=1.7*crouch;L[1]+=.7*crouch
    if s=='LANDING_SPECIAL':
        # Match the helpless fall, catch his balance, then retrieve the wand.
        start=1-ease(1,16,t)
        recoil=f(1,5,6,16)
        A=mix(A,np.array([-2.,2.8,-3.4]),start)
        A[0]-=3*recoil
        L=mix(L,np.array([3.,3.7,3.]),start)
        nod=mix(nod,24,start)+9*recoil
        roll+=9*start-5*recoil
        wand=mix(wand,-38,start)-12*recoil+8*f(12,16,16,22)
        twist=-46*recoil
    if 'JUMP_' in s and s!='JUMP_SQUAT':
        rise=(1-ease(n*.28,n*.8,t))
        lean-=10*rise;nod-=14*rise;step=1.6*rise;toe=18*rise;lift=.6
        kick=1.6*(1 if s.endswith('_F') else -1)*rise
        wand=55-34*rise;A[1]+=4*rise;L[1]+=2.8;roll=7*sin(pi*u)
        if s.startswith('AIR'):roll-=12*rise;L[0]+=2*rise
    if s.startswith('FALL'):
        helpless=s=='FALL_SPECIAL'
        lift=.45+.15*wave;lean=7+2*wave;nod=11+3*wave;step=.7+.45*wave
        toe=-9+6*pulse;kick=.35*wave;roll=4*wave
        A=np.array([-2,-1.4+wave,4]);L=np.array([3,1.3-wave,3]);wand=66+8*wave
        if helpless:
            A=np.array([-2.,2.8+wave,-3.4]);L[1]+=2.4;wand=-38+14*pulse;nod=24;roll+=9;toe=-25
        elif s=='FALL_AERIAL':look+=7;L[1]+=1;cant+=6
    if s.startswith('GLYPH'):
        # A magician's flourish, then a hard point from the elbow on tick 14.
        coil=f(0,9,9,14);cast=f(9,14,17,34);bounce=f(14,19,19,29)
        lean+=-12*coil+12*cast-5*bounce;yaw+=-13*coil+21*cast
        look+=14*cast;nod+=-11*coil+10*cast
        reach+=.8*cast-.5*coil
        A+=np.array([-.8,3.9,-7])*coil+np.array([1.8,1.35,2.2])*cast
        L+=np.array([1,3,-1])*coil+np.array([1,-.4,-6])*cast
        wand+=-81*coil+56*cast+11*bounce;twist-=6*cast
        if s.endswith('AIR'):step=1.05;toe=10;kick=-.55;roll=8*coil
    if s.startswith('HEX'):
        # Wind both wrists in, spring open, then shake the sparks off.
        pinch=f(0,4,4,8);burst=f(4,8,10,18);snap=f(10,14,14,21)
        yaw+=14*pinch-32*burst+7*snap;look-=22*burst
        A+=np.array([1.,1.6,-.8])*pinch+np.array([-2.3,3,-7.8])*burst
        L+=np.array([-.5,2.5,0])*pinch+np.array([2,2.1,1])*burst
        wand+=40*pinch-102*burst+15*snap;nod+=24*pinch-23*burst+9*snap
        roll+=9*burst-8*snap;lean+=10*pinch-8*burst+5*snap
        lift+=.81*burst-.32*pinch-.19*snap;twist+=32*burst
        spread=burst
        if s.endswith('AIR'):toe=16*burst;step=-1.2*burst
    if s.startswith('USP'):
        # Crouch, spring into the saddle, surge up, then lose the ride.
        squat=f(0,4,5,9);ride=f(3,9,27,37);surge=f(6,13,14,25)
        brake=f(21,28,30,36);flail=ease(26,39,t)
        lean+=17*squat+21*ride-6*surge-18*brake+6*flail
        nod+=17*squat-19*ride-14*surge+16*brake+22*flail
        yaw-=17*ride;look+=9*ride;roll-=8*ride-6*wave*ride-9*flail
        lift+=-.32*squat+1.09*ride+.22*surge+.45*flail
        reach+=.37*ride-.66*brake
        A=mix(A,np.array([-2.4,3.1,-2.9]),ride)
        A[1]+=1.1*surge;A=mix(A,np.array([-2.,2.8,-3.4]),flail)
        L=mix(L,np.array([-1.8,-4.6,3.2]),ride)
        L=mix(L,np.array([3.,3.7,3.]),flail)
        wand+=38*squat-6*ride-15*surge-34*brake-71*flail
        twist-=16*ride;toe=11*ride-25*flail;step=.67*ride+.7*flail
        spread=.68*ride
    if s.startswith('JAB') or 'TILT' in s or 'SMASH' in s or s=='DASH_ATTACK' or s in ('NAIR','FAIR','BAIR','UAIR','DAIR'):
        family=s.split('_')[0] if s.startswith(('FTILT','FSMASH')) else s
        start,end,angle={'JAB_1':(5,8,65),'JAB_2':(8,12,84),'FTILT':(9,14,87),
            'UTILT':(9,16,-6),'DTILT':(8,14,114),'DASH_ATTACK':(9,17,100),
            'FSMASH':(17,23,90),'USMASH':(13,19,2),'DSMASH':(15,20,120),
            'NAIR':(6,21,63),'FAIR':(10,21,101),'BAIR':(9,20,-99),
            'UAIR':(7,19,0),'DAIR':(12,26,169)}[family]
        slope=(-1 if 'HIGH' in s else 1 if 'LOW' in s else 0)*(.5 if 'MID' in s else 1)
        angle+=slope*17
        wind=f(0,start*.6,start*.64,start+1)
        hit=f(start*.56,start,end,min(n-1,end+11));after=f(end-2,end+3,end+4,n)
        strong='SMASH' in s;low=family in ('DTILT','DSMASH');up=family in ('UTILT','USMASH','UAIR')
        air=family in ('NAIR','FAIR','BAIR','UAIR','DAIR')
        rear=family=='BAIR'
        a=np.array([-.5,-.4-slope*1.1,5.0]);l=np.array([2.,0.,-3.8])
        if up:a=np.array([-2.,4.5,1.8]);l=np.array([3.,-1.,2.])
        if low:a=np.array([-1.,-2.5,4.]);l=np.array([2.,2.,-2.])
        if rear:a=np.array([-1.,-.4,-5.]);l=np.array([2.,2.,2.])
        if family=='JAB_1':l=np.array([-1.,-.3,5.]);a=np.array([-3.,.2,1.])
        if family=='NAIR':l=np.array([2.,1.,-4.]);a=np.array([-1.,1.,4.]);roll+=13*hit
        if family=='DAIR':a=np.array([-1.,-3.,3.8]);l=np.array([3.,2.7,-1.]);step=-1.1*hit
        if family=='DASH_ATTACK':a=np.array([-1.,-.5,5.]);l=np.array([-.5,-.2,5.]);lift+=.7*hit
        if family=='FAIR':kick=.7*hit;toe=9*hit;step=1.65*hit
        if family=='BAIR':kick=-1.2*hit;toe=-18*hit;step=1.3*hit
        if air:lift+=.48;roll-=7*wind;toe+=10
        if up:lift+=.56*hit;nod-=27*hit;wand+=30*wind
        if low:lift-=.3*hit;nod+=16*hit
        if family=='JAB_1':
            yaw-=32*hit;lean+=8*hit;nod+=4*hit;wand-=29*hit
        else:
            if not rear:
                A+=np.array([0.,2.,-6 if strong else -3])*wind
                wand-=(65 if strong else 34)*wind
            else:
                A+=np.array([0.,1.,.5])*wind
            lean+=(-13 if strong else -5)*wind+(-8 if up else -14 if rear else 22 if low or strong else 13)*hit
            nod+=-7*wind+(8 if not up else -5)*hit
            yaw+=(-16*wind+24*hit)*(-1 if rear else 1)
            wand+=(angle-33)*hit+(21 if not rear else -21)*after
            if family in ('UTILT','UAIR'):wand+=hit*mix(22,-28,ease(start,end,t))
            if family=='JAB_2':
                wand+=hit*mix(-32,21,ease(7,13,t));nod+=6*hit
            if family=='FTILT':
                lean-=6*hit;roll+=10*hit;wand-=7*hit
            if family=='DASH_ATTACK':
                lean+=13*hit;toe=-16*hit;step=1.6*hit;kick=-.5*hit
            if family=='DSMASH':wand-=10*hit
            if family=='DAIR':nod+=26*hit;look+=15*hit;roll-=7*hit
            if family=='FAIR':wand+=hit*mix(-39,13,ease(start,end,t))
            if strong:reach+=1.1*hit-.4*wind;spread+=.55*(wind+hit)
            if family=='NAIR':yaw+=18*hit*sin(phase*2);wand+=27*hit*cos(phase*2)
        # Follow through after contact. Preserve the original active ticks.
        recover=f(end-1,end+5,end+6,n)
        settle=f(end+4,min(n-2,end+10),min(n-2,end+10),n)
        cant+=-6*wind+7*recover-3*settle
        nod+=4*recover-3*settle
        twist+=(-18 if rear else 18)*recover-9*settle
        wand+=(10 if strong else 6)*(recover-settle)
        look-=11*wind-6*recover
        L[1]+=1.1*recover-.7*settle
        A=mix(A,a,hit);L=mix(L,l,hit)
        if rear:look-=92*hit
        if family=='DSMASH':
            back=f(22,31,37,51)
            A=mix(A,np.array([-1.,-2.6,-4.]),back);yaw-=28*back;look-=97*back
            L=mix(L,np.array([2.,2.,3.]),back);lean-=9*back;wand-=150*back
            reach-=.65*back
    if s in ('GRAB','GRAB_PULL','HOLD','THROW_F','THROW_B'):
        # The front palm is the victim anchor. Keep it still during inspection.
        waiting=s=='HOLD'
        stage=1 if s in ('GRAB_PULL','HOLD') else f(3,10,13,24) if s=='GRAB' else 1-ease(24,n,t)
        catch= f(3,10,13,24) if s=='GRAB' else 1-ease(0,n,t) if s=='GRAB_PULL' else 0
        lift+=.06*stage
        reach+=.65*stage+1.15*catch
        lean+=6*stage+8*catch;yaw-=23*stage+8*catch;look+=18*stage
        L=mix(L,np.array([-.8,-.7-1.35*catch,4.8]),stage)
        A=mix(A,np.array([-2.8,1.,-3.5]),stage);wand-=46*stage
        if waiting:
            nod+=9*wave;cant+=9*pulse;wand-=18*wave
            A[1]+=1.15*wave
        if s=='THROW_F':
            draw=f(0,11,13,20);shove=f(13,20,23,38)
            L[1]+=2.3*draw+1.5*shove
            reach+=-1.0*draw+2.3*shove;lean+=-14*draw+18*shove
            yaw-=15*shove;nod+=14*shove
            wand+=87*shove;A[2]+=5.2*shove
        if s=='THROW_B':
            liftup=f(0,13,16,22);flip=f(13,22,26,41)
            L=mix(L,np.array([.7,5.,1.8]),liftup)
            L=mix(L,np.array([2.,2.,-4.5]),flip)
            yaw+=67*flip;lean-=20*liftup+15*flip;nod-=32*liftup
            look-=94*flip;wand+=84*flip;A[2]+=6*flip
            reach-=1.25*flip
    if s.startswith('LANDING_') and s[8:] in ('NAIR','FAIR','BAIR','UAIR','DAIR'):
        key=s[8:];residual=1-ease(0,n-2,t)
        wand+=dict(NAIR=14,FAIR=47,BAIR=-122,UAIR=-51,DAIR=33)[key]*residual
        if key=='BAIR':
            A[2]-=7*residual;look-=75*residual
        if key=='UAIR':
            A[1]+=5.7*residual;nod-=28*residual
        if key=='DAIR':
            A[1]+=1.8*residual;roll+=8*residual
        if key=='FAIR':L[2]-=5*residual
    if s in ('MENU_SELECTED','MENU_VICTORY_1','MENU_VICTORY_2','MENU_LOSE','TAUNT'):
        # Kamek fusses over the spectacles before acknowledging his audience.
        yaw=0;look=-4;nod=0
        if s in ('MENU_SELECTED','TAUNT'):
            unit=n/60
            bow=f(2*unit,11*unit,14*unit,22*unit)
            salute=f(14*unit,25*unit,37*unit,54*unit)
            tiphat=f(29*unit,35*unit,39*unit,46*unit)
            look+=(-13 if s=='TAUNT' else 0)+12*bow-11*salute
            nod+=17*bow-12*salute+9*tiphat
            lean+=8*bow-6*salute;roll-=10*salute
            L=mix(L,np.array([-.85,4.3,2.55]),bow)
            L=mix(L,np.array([3.,-.3,1.5]),salute)
            A=mix(A,np.array([-2.8,-2.,2.4]),bow)
            A=mix(A,np.array([-3.6,3.,1.3]),salute)
            wand+=30*bow-76*salute+18*tiphat;twist+=51*salute
            lift+=.45*salute;step+=.55*salute
        if s=='MENU_VICTORY_1':
            # Laugh in three pulses, then an exaggerated court bow.
            laugh=sin(t*pi/8)*f(0,9,42,53);bow=f(53,74,86,110)
            A+=np.array([0,2.,-2.])*laugh+np.array([-1.,-1.7,-4.])*bow
            wand+=12* laugh-82*bow;lean+=4* laugh+34*bow
            nod-=12*abs(laugh);nod+=33*bow
            roll=4* laugh+6*bow;L+=np.array([-3.,0,0])*bow
            lift+=.22*abs(laugh)
        if s=='MENU_VICTORY_2':
            hover=f(10,35,80,105)
            lean-=7*hover;lift+=hover*(3+.45*pulse)
            yaw+=42*wave*hover;look+=23*wave*hover
            roll+=11*wave*hover;A[1]+=5.4*hover;L[1]+=3*hover
            wand+=(-68+10*pulse)*hover;step+=hover;toe=-16*hover
        if s=='MENU_LOSE':
            # Sour little clap against the shaft.
            clap=.5-.5*cos(2*phase);lean+=5;nod+=13+5*wave;cant-=5
            # Point the jewel away from the lenses and clap down by the belt.
            wand=94+6*clap;twist=-61+5*clap
            A=np.array([.8+1.25*clap,-2.1,3.9])
            L=np.array([-1.1-1.6*clap,-1.3,4.])
            nod+=4*clap;roll-=3*clap
        if s=='TAUNT':
            # Two smug little snickers in the salute.
            sneer=sin((t-23)*pi/6)*f(19,25,42,48)
            nod+=8*sneer;cant-=5*sneer;lean+=4*sneer
            lift+=.18*abs(sneer);A[1]+=.85*sneer;wand-=9*sneer
            fade=ease(45,n,t);look=mix(look,-24,fade);yaw=fade*5
    if s=='ENTRANCE_ARRIVE':
        # Settle from a spell, feet trailing behind the robe.
        fly=1-ease(4,n,t);lift=fly*8;lean+=18*fly;nod+=11*fly
        wand+=35*fly;roll+=10*fly*sin(phase);toe=-27*fly
        A[1]+=fly;L[1]+=3.4*fly;step=1.6*fly
    if s=='ENTRANCE_SETTLE':
        bob=f(0,4,6,n);lean+=14*bob;nod+=15*bob;wand+=31*bob
        spread=.6*bob;lift-=.45*bob
    # Ease the wrist back into the idle guard.
    if s!='IDLE' and not s.startswith(('WALK','FALL','MENU_','CROUCH','RUN','GRAB','ENTRANCE')) and s!='HOLD':
        guard=1-ease(0,4,t) if not s.startswith(('LANDING','THROW')) else 0
        if not s.startswith(('USP','AIR_JUMP','JUMP','DASH')):guard+=ease(n-6,n,t)
        wand+=9*guard;twist-=29*guard
    rot=[np.eye(3) for _ in range(26)];p=xyz.copy()
    def child(j,m):
        r=parent[j];rot[j]=m;p[j]=p[r]+rot[r]@(xyz[j]-xyz[r])
    p[1]+=S*np.array([0,lift,reach])
    chest=ry(yaw*D)@rx(lean*D)@rz(roll*D)
    child(2,chest);child(7,chest)
    child(8,ry(look*D)@rx(nod*D)@rz(cant*D))
    for j,d in ((3,L),(9,A)):
        child(j,chest);arm=direction(j+1,d);child(j+1,arm);child(j+2,arm)
        child(j+3,arm if j==3 else ry(twist*D)@rx(wand*D)@upright)
    child(13,rot[12]);child(14,np.eye(3))
    if s.startswith('USP'):
        show=max(.001,f(2,7,30,36))
        pitch=9+18*surge-10*brake
        rot[14]=rx(-pitch*D)*show
        seat=np.array([0.,75+20*ride+10*surge,reach*S-15])
        grip=p[6]-rot[14]@np.array([0.,12.,187.])
        p[14]=mix(seat,grip,f(4,7,29,34))
    if s.startswith('HEX'):
        show=max(.001,f(2,8,11,18)*(1+.12*f(7,11,12,16)))
        rot[14]=rx((55-138*ease(2,18,t))*D)*show
        p[14]=np.array([0.,256+46*burst,0])
    for j,sig in [(15,1),(20,-1)]:
        for k in range(j,j+5):child(k,np.eye(3))
        walking=s.startswith('WALK') or s in ('RUN','DASH','RUN_TURN','RUN_BRAKE')
        swing=max(0,kick*sig)
        airborne=s.startswith(('AIR_JUMP','FALL','GLYPH_AIR','USP_','HEX_AIR')) or s in (
            'NAIR','FAIR','BAIR','DAIR','UAIR','JUMP_B','JUMP_F')
        angle=sig*toe
        if walking:angle*=min(1,swing*3.5)
        if s.startswith('USP'):angle+=18*ride
        foot=rx(angle*D)@ry(sig*(8+spread*4)*D)
        h=-(sole(j+4)@foot[1]).min()-xyz[j+4,1]
        if s in ('ENTRANCE_ARRIVE','MENU_VICTORY_2'):h+=S*max(0,lift)
        elif airborne:h+=S*(.22*max(0,lift)+.23*swing)-abs(sin(angle*D))*55
        elif walking:h+=S*.65*swing**2
        if s.startswith('USP'):h+=ride*(27+9*sig)
        stagger=.93 if not walking and not airborne else .08
        if s in ('RUN_TURN','RUN_BRAKE'):stagger+=.85*(1-rush)
        if s=='RUN_TURN':stagger-=.75*f(6,13,22,n)
        stagger-=.78*crouch
        width=spread*.51
        if s in ('RUN_BRAKE','RUN_TURN'):width=spread*.14-.33*sin(pi*u)
        if crouch:width-=.58*crouch
        for k in (j+3,j+4):
            rot[k]=foot
            trail=47*ride if s.startswith('USP') else 52*crouch
            p[k]=xyz[k]+np.array([sig*width*S,h,sig*(step+stagger)*S-trail])
    return np.concatenate([np.stack(rot)@R,p[:,:,None]],axis=2)
