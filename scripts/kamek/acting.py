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
        peer=f(59,76,86,111)
        lean+=2*pulse+7*peer;lift=.10*pulse;nod+=2*wave+9*peer
        look+=9*peer;cant+=5*wave;A[1]+=wave*.55;wand+=5*wave-13*peer
        L+=peer*np.array([-.4,3.4,-1.1])
    if s.startswith('WALK') or s in ('RUN','DASH','RUN_TURN','RUN_BRAKE'):
        run=not s.startswith('WALK')
        q=phase*(2 if s.startswith('WALK') or s=='DASH' else 1)
        speed=1. if s in ('RUN','DASH') else .62
        stride=sin(q);rush=1 if run else .22
        if s in ('RUN_BRAKE','RUN_TURN'):
            rush=1-ease(0,13,t);stride=cos(phase)*rush
            lean-=13*sin(pi*u);wand+=32*sin(pi*u);spread=sin(pi*u)
            if s=='RUN_TURN':yaw-=42*sin(phase);look-=60*sin(phase)
        step=1.85*speed*stride;kick=.77*speed*cos(q);toe=9*speed*stride
        lift=.24*abs(cos(q))*speed+.38*rush;roll=3*stride;nod-=5*rush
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
        pinch=f(0,4,4,8);burst=f(4,8,11,n)
        A+=np.array([1.,1.6,-.8])*pinch+np.array([-3,2,-6])*burst
        L+=np.array([-.5,2.5,0])*pinch+np.array([3,2,0])*burst
        wand+=37*pinch-91*burst;nod+=22*pinch-20*burst
        roll+=11*burst;lean+=8*pinch-5*burst;lift+=.62*burst
        spread=burst
        if s.endswith('AIR'):toe=20;step=-1.3
    if s.startswith('USP'):
        squat=f(0,4,5,9);fly=f(5,10,20,35);flail=ease(22,40,t)
        A+=np.array([-.4,2,-1])*squat+np.array([1,6,-1])*fly+np.array([0,4.3,-7.4])*flail
        L+=np.array([2,-.2,-6])*fly+np.array([2,5.2,-1])*flail
        wand+=43*squat-24*fly-71*flail;lean+=16*squat-17*fly+5*flail
        nod+=26*squat-30*fly+22*flail;roll+=12*flail+7*fly*wave
        toe=-24*fly-25*flail;kick=-.75*fly;step=1.4*fly+.7*flail
        lift+=-.4*squat+.45*(fly+flail)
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
            fade=ease(45,n,t);look=mix(look,-24,fade);yaw=fade*5
    if s=='ENTRANCE_ARRIVE':
        # Settle from a spell, feet trailing behind the robe.
        fly=1-ease(4,n,t);lift=fly*8;lean+=18*fly;nod+=11*fly
        wand+=35*fly;roll+=10*fly*sin(phase);toe=-27*fly
        A[1]+=fly;L[1]+=3.4*fly;step=1.6*fly
    if s=='ENTRANCE_SETTLE':
        bob=f(0,4,6,n);lean+=14*bob;nod+=15*bob;wand+=31*bob
        spread=.6*bob;lift-=.45*bob
    # The cloth covers the ankle seam even during a full stride.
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
    child(13,rot[12]);child(14,chest)
    for j,sig in [(15,1),(20,-1)]:
        for k in range(j,j+5):child(k,np.eye(3))
        foot=rx(sig*toe*D)@ry(sig*(8+spread*5)*D)
        h=max(0,kick*sig)*.53+abs(sin(toe*D))*1.3
        for k in (j+3,j+4):
            rot[k]=foot
            p[k]=xyz[k]+np.array([sig*spread,h+max(0,lift*(1 if s in ("ENTRANCE_ARRIVE","MENU_VICTORY_2") else .48)),sig*step])*S
    return np.concatenate([np.stack(rot)@R,p[:,:,None]],axis=2)
