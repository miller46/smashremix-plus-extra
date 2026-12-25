"""Gyarados timing in 60 Hz ticks. Absolute orientations along the two arches."""
from body import *
from functools import lru_cache
@lru_cache(None)
def surface():
    faces=list(mesh())
    return {j:np.unique(np.vstack([pts for k,pts,*_ in faces if j==k]),axis=0)-xyz[j]
            for j in (4,8,10,11,15,16,17,18,19,21,22,23,24)}
D=pi/180
def ease(a,b,t):
    x=max(0,min(1,(t-a)/(b-a)))
    return x*x*(3-2*x)
front=[1,2,3,7,9,8]
back=[1,15,16,17,18,19,21,22,23,24]

def pose(s,t,n):
    q=t*2*pi/n
    def f(a,b,c,d,u=t):return ease(a,b,u)*(1-ease(c,d,u))
    def arc(a,b):return sin(pi*max(0,min(1,(t-a)/(b-a))))
    # Pose weights and delayed waves, in the camera's YZ plane.
    rear=low=tilt=lift=strike=sweep=swim=spin=bank=look=jaw=0.
    bite=0.;sway=3;wave=q;coil=0;whip=0
    air=s.endswith('_AIR') or s.startswith(('AIR_JUMP','JUMP_F','JUMP_B','FALL','USP_')) or s in ['NAIR','FAIR','BAIR','UAIR','DAIR']
    if s=='IDLE':
        rear=.14*sin(2*q);look=-19*f(46,73,91,120);jaw=7*sin(2*q-.9)
        tilt=5*sin(2*q-.5);sway=6
    if s.startswith('WALK') or s in ['DASH','RUN','TURN','RUN_TURN','RUN_BRAKE']:
        speed={'WALK_SLOW':.34,'WALK_MEDIUM':.55,'WALK_FAST':.75}.get(s,1.)
        if s.endswith(('TURN','BRAKE')):speed*=1-ease(2,n,t)
        swim=speed;low=.4*speed;tilt=6*speed
        wave=q*(2 if s.startswith('WALK') else 1)
        sway=3+14*speed
        if 'TURN' in s:
            look=-58*arc(0,n);bank=17*arc(0,n);coil=arc(0,n)
        if s=='RUN_BRAKE':rear=.9*arc(0,n);sweep=28*arc(1,n);jaw=-14*arc(0,n)
    if s.startswith('CROUCH') or s=='JUMP_SQUAT':
        low=.8*({'CROUCH_IDLE':1,'CROUCH_END':1-ease(0,n,t)}.get(s,ease(0,n,t)))
        coil=low;tilt=-14*low;bite=.36*low
    if air:
        swim=.46;sway=9;lift=48;tilt=4;low=.19
    if s.startswith(('JUMP_F','JUMP_B','AIR_JUMP')):
        stroke=f(0,7,9,min(n,24));turn=s.endswith('_B')
        swim+=.81*stroke;wave=2*q-.8
        rear=(1 if turn else .65)*stroke;low+=(-.34 if turn else .2)*stroke
        tilt-=27*stroke;bank+=(-11 if turn else 9)*stroke
        jaw+=10*stroke;whip=.6*stroke
        if s=='AIR_JUMP_F':
            # Move the neck with the rising jaw. Send the crest ahead
            # on release and delay the back half of the wave.
            rear+=.24*stroke;low-=.16*stroke
            strike+=.52*arc(5,22);whip+=.38*arc(7,25)
        if s=='AIR_JUMP_B':
            coil+=.38*arc(5,20)
    if s.startswith('FALL'):
        coil=.37+.16*sin(q);tilt+=12+6*sin(q);swim=.8
        if s=='FALL_SPECIAL':tilt+=17;low=.5;coil=.65;whip=.38
    if s.startswith('LANDING'):
        crush=f(-3,3,5,n);low=(.74 if s in ('LANDING_SPECIAL','LANDING_DAIR','LANDING_HEAVY') else .36)*crush
        tilt=12*crush-14*arc(6,n);sweep=23*crush;coil=.6*crush
        if s=='LANDING_BAIR':look=-42*(1-ease(0,n,t))
    if s.startswith(('JAB','FTILT','FSMASH')) or s in ('DASH_ATTACK','DTILT','DSMASH'):
        smash=s.startswith('FSMASH')
        a=17 if smash else 5 if s=='JAB_1' else 15 if s=='DSMASH' else 8 if s in ('JAB_2','DTILT') else 9
        wind=f(-1,a-4,a-3,a)
        h=f(a-4,a,a+(6 if smash else 3),n-5 if s!='DSMASH' else 29)
        angle=(1 if s.endswith('HIGH') else -1 if s.endswith('LOW') else 0)*(.5 if 'MID' in s else 1)
        rear=.85*wind;low=h*(.94-.27*angle)
        strike=h*(1 if smash else .34 if s=='JAB_1' else .68)
        bite=f(a-2,a+2,a+4,n-5);jaw=13*wind
        tilt=7*h-19*angle*h;bank=(14 if s=='JAB_2' else -11)*h;look=19*wind
        if s in ('DTILT','DASH_ATTACK','DSMASH'):
            tilt=15*h;low=1.03*h
        if s=='DASH_ATTACK':swim=h;wave=q*2;strike=h*.92
        if s=='DTILT':look=-22*h;bank=23*h;strike=.1*h;low=.42*h
        if s=='DSMASH':
            whip=f(20,30,35,49);sweep=-52*whip;look=-48*whip
    if s in ('USMASH','UTILT'):
        a=13 if s=='USMASH' else 9
        down=f(0,a-3,a,a+5);up=f(a,a+5,a+7,n-5)
        low=down;rear=up*(1 if a==13 else .64);strike=.28*down
        tilt=14*down-(56 if a==13 else 32)*up
        bank=(-18 if a==9 else 6)*up;coil=.67*down;whip=.8*up;bite=.68*down
    if s in ('NAIR','FAIR','BAIR','DAIR','UAIR'):
        h=f(1,8,18,n-6);k=f(6,11,21,n-7)
        if s=='NAIR':coil=1.2*h;look=-51*h;bank=24*h;swim=1.3*h;wave=2*q;low+=.38*h
        if s=='FAIR':low+=.41*h;strike=k;tilt+=9*k;bite=f(9,13,17,27);rear=.54*arc(0,9)
        if s=='BAIR':look=-62*h;whip=h;sweep=-14*h;low+=.29*h
        if s=='UAIR':rear=1.16*h;tilt-=62*h;whip=h;low-=.26*h;jaw+=13*h
        if s=='DAIR':low+=.95*k;tilt+=51*k;coil=.92*k;lift-=244*k;bank=16*k;bite=.51*k
    if s.startswith('RAGE'):
        gather=f(0,5,6,10);blast=f(5,10,34,45)
        recoil=sum(arc(i,i+6) for i in (10,16,22,28))
        low=1.035*blast;rear=.94*gather;tilt=-5*blast+2.3*recoil-20*gather
        strike=.41*blast-.095*recoil;coil=.4*gather;whip=.35*blast+.18*recoil
        jaw=6*blast;bite=.56*gather;bank=4*gather
    if s.startswith('BEAM'):
        wind=f(0,11,17,29);burst=f(19,27,33,55)
        coil=1.48*wind+.5*burst;rear=burst;low=.61*wind
        look=-48*wind;bank=21*wind;tilt=-31*burst;wave=q*3;sway=22*wind+3
        sweep=64*wind-30*burst;jaw=11*burst
        # Twist into each pull, throw the crest through on the breaking wave.
        pull=arc(7,15)-arc(15,23)
        throw=arc(22,36)
        look+=47*pull+66*throw;bank+=23*pull-32*throw
        tilt+=15*pull-16*throw;low+=.38*pull
        lift+=42*abs(pull)+92*throw;whip+=.6*pull+1.05*throw
        sweep+=61*pull+87*throw;coil-=.45*throw
    if s.startswith('USP'):
        wind=f(0,4,5,9);rise=f(4,10,18,34);peak=arc(13,34)
        low=.92*wind+.4*ease(21,40,t);rear=1.1*rise;lift=12*rise
        tilt=4*wind-64*rise+22*peak+26*ease(27,40,t)
        jaw=9*rise;coil=wind+.56*ease(23,40,t);whip=1.56*rise
        swim=.62*rise;wave=q*1.4
    if s in ('GRAB','GRAB_PULL','HOLD','THROW_F','THROW_B'):
        h=f(4,10,14,n) if s=='GRAB' else 1
        pull=0 if s=='GRAB' else ease(0,n,t) if s=='GRAB_PULL' else 1
        low=h-.52*pull;strike=.12*h;tilt=8*h-9*pull;bite=.55*pull
        if s=='HOLD':tilt+=3*sin(q);look=6*sin(q)
        if s.startswith('THROW'):
            b=s=='THROW_B';out=f(8,22 if b else 20,24,n-4);end=1-ease(23,n,t)
            low*=end;strike=strike*end+(.9 if not b else -.45)*out
            rear=(1.56 if b else .37)*out;look=(-69 if b else 0)*out;tilt-=47*out
            bite*=1-ease(13,20,t);whip=.72*out
    if s.startswith('MENU') or s.startswith('ENTRANCE') or s=='TAUNT':
        if s=='MENU_LOSE':
            low=.98+.04*sin(q);bite=.78;coil=.91;tilt=19;look=-9;wave=2*q
        elif s=='TAUNT':
            challenge=f(0,11,21,28);roar=f(20,27,37,55)
            low=challenge;rear=.94*roar;tilt=8*challenge-35*roar+5*sin(5*q)*roar
            bite=.68*challenge;whip=roar;jaw=18*roar;bank=9*roar
        elif s=='MENU_SELECTED':
            wind=f(0,.2*n,.27*n,.38*n);roar=f(.23*n,.4*n,.64*n,n)
            rear=wind;low=.43*roar;strike=.81*roar;tilt=-14*roar;look=-15*roar
            bite=.76*wind+.83*arc(.44*n,.59*n);bank=11*roar;whip=roar
        elif s=='MENU_VICTORY_2':
            spin=360*ease(8,.71*n,t);sweep=-39*arc(0,.71*n)
            rear=arc(.55*n,n);whip=arc(0,n);tilt=-25*rear;wave=3*q
        elif s=='ENTRANCE_ARRIVE':
            coil=1-ease(0,n,t);low=coil;look=-77*coil;spin=180*coil;whip=arc(0,n)
        else:
            rear=f(.04*n,.39*n,.65*n,n);tilt=-38*rear+6*sin(5*q)*rear
            low=.63*arc(0,.34*n);whip=rear;look=-18*rear;jaw=15*rear
    native=s.startswith('NATIVE_')
    if native:
        y=t/n
        if s in ('NATIVE_ROLL_F','NATIVE_ROLL_B'):
            fold=f(0,.23,.57,.98,y)
            low=1.12*fold;coil=1.2*fold;bank=19*fold;bite=.63*fold
            look=(-61 if s.endswith('F') else 53)*fold
            sweep=44*sin(q)*fold;wave=2*q
        elif s=='NATIVE_PICK':
            low=1.25*ease(0,.68,y);coil=.22*low;tilt=15*low;bite=.7*ease(.71,.96,y)
        elif s in ('NATIVE_TECH','NATIVE_RISE'):
            fold=1-ease(.09,.78,y)
            low=1.18*fold;coil=fold;tilt=4*fold;bank=-21*fold
            rear=.71*arc(.46*n,n);look=-42*fold;bite=.48*fold
        else:
            flinch=f(0,.18,.44,1,y)
            rear=.9*flinch;bank=21*flinch;look=-36*flinch;jaw=17*flinch
            tilt=-22*flinch;whip=.45*flinch
    if not air or s.startswith(('RAGE','BEAM')) or s=='USP_GROUND':
        low*=.68
    # Blend into the adjacent silhouette where the engine cuts directly.
    if s in ('JUMP_F','JUMP_B'):
        u=1-ease(0,6,t)
        low+=(.544-low)*u;tilt+=(-11-tilt)*u;bite=.288*u
        coil+=.8*u;lift*=1-u
    elif s=='JAB_2':
        u=1-ease(0,4,t)
        low+=(.49-low)*u;strike+=.24*u;bite+=.75*u;rear*=1-u
    elif s.startswith('USP_'):
        u=ease(30,40,t)
        low+=(.5-low)*u;coil+=(.65-coil)*u;whip+=(.38-whip)*u
        lift+=(48-lift)*u;tilt+=(33-tilt)*u
    elif s.startswith('LANDING'):
        special=s=='LANDING_SPECIAL';down=s=='LANDING_DAIR'
        u=1-ease(0,7,t)
        low+=((.71 if down else .5 if special else .24)-low)*u
        tilt+=((25 if down else 33 if special else 15)-tilt)*u
        coil+=((.91 if down else .65 if special else .38)-coil)*u
        if down:bite+=.51*u;bank+=16*u
    # One traveling stroke. Offsets are phases measured along the spine,
    # beginning at the crown, passing through the belly and ending at the fan.
    travel=0.;phase=q
    if s=='IDLE':
        travel=.48;phase=2*q
    elif s.startswith('WALK') or s in ('DASH','RUN','RUN_TURN','RUN_BRAKE','TURN'):
        phase=wave
        travel=(.52+.47*swim) if 'TURN' not in s else .48
        if s=='RUN_BRAKE':travel=1-.52*ease(0,n,t)
    elif s.startswith(('JUMP_F','JUMP_B','AIR_JUMP','FALL')):
        phase=q+(.44 if s.endswith('_B') else 0)
        travel=1.0 if s!='FALL_SPECIAL' else .72
        if s.startswith('JUMP_'):travel*=ease(0,6,t)
    elif s.startswith('USP_') and t>=30:
        travel=.72*ease(30,40,t)
        phase=(t-40)*2*pi/32
    elif s.startswith('LANDING'):
        travel=.48*ease(3,n,t)
    if travel:
        sway=4+6*travel
        bank+=travel*8*sin(phase+.43)
        look+=travel*9*cos(phase+.12)
        # Allow the belly to rise and roll instead of pinning the hips
        # to a single point. The player marker and physics stay unchanged.
        lift+=travel*(94+87*sin(phase-2.28))
    # Chain rotation is evaluated at each ring. Adjacent rings share pivots.
    p=xyz.copy();rot=[np.eye(3) for _ in xyz]
    p[1]+=[0,lift,(128 if s.startswith('FSMASH') else 28)*strike]
    if travel:
        p[1]+=[34*travel*cos(phase-2.2),0,48*travel*sin(phase-1.3)]
        rot[1]=ry(D*travel*10*cos(phase-2.3))@rx(D*travel*14*sin(phase-2.3))@rz(D*travel*8*sin(phase-2))
    def join(j,k,m):
        p[j]=p[k]+rot[k]@(xyz[j]-xyz[k]);rot[j]=m
    for i,j in enumerate(front[1:]):
        ang=low*[18,52,86,66,0][i]-rear*[13,19,25,25,0][i]
        ang+=strike*[11,3,-14,-16,0][i]+(tilt if j==8 else 2.5*sin(wave+.5*i))
        yaw=sway*sin(wave+i*.72)+look*(i/4)**2
        if travel:
            u=phase-(4-i)*.46
            ang+=travel*(7 if j==8 else 15)*sin(u)
            yaw+=travel*9*cos(u+.42)
        if native and j!=8:
            # The reaction bank shares the same neck rotation between the
            # fixed spine rings. The jaw still has its own track.
            join(j,front[i],ry(D*look*.32)@rx(D*(40*low-19*rear)))
        else:
            join(j,front[i],ry(D*yaw)@rx(D*ang)@rz(D*bank*(i/4)**2))
    join(4,8,rot[8]@rx(D*(jaw*.73-61*bite)))
    for i,j in enumerate([10,11]):
        join(j,8,rot[8]@rx(D*(-9+12*sin(wave-.5*i)-65*low))@ry(D*(1-2*i)*(7+8*sin(2*wave))))
    for j in [5,6,12,13]:join(j,8,rot[8])
    for i,j in enumerate(back[1:]):
        k=(i+1)/9
        ang=(5+11*swim)*sin(wave-.58*i)+whip*(26-52*k)+coil*(53*k-11)
        yaw=(8+sway)*sin(wave-.47*i)+sweep*k+coil*(35+56*k)
        if travel:
            u=phase-2.32-(i+1)*.52
            ang=(14+17*k)*travel*sin(u)+whip*(23-43*k)+coil*(43*k-10)
            yaw=(13+13*k)*travel*cos(u+.39)+sweep*k+coil*(28+46*k)
        elif s.startswith(('RAGE','BEAM','USP')) or s in ('FAIR','UAIR','NAIR','DAIR'):
            # Keep the reactive rings in motion while preserving attack sockets.
            u=2*q-2.3-i*.59
            ang+=(6+5*k)*sin(u)
            yaw+=9*k*cos(u)
        if s=='DTILT':
            # Bring the fan around the near hip and fan it along the floor.
            h=f(0,8,14,n-2)
            yaw+=( [68,134,158,194,212,211,200,190,175][i]-yaw)*h
            ang+=([-20,-42,-43,-21,0,24,24,15,76][i]-ang)*h
        if s=='BAIR':
            h=f(3,10,18,n-5)
            ang+=([-27,-51,-40,-15,9,32,44,53,77][i]-ang)*h
        twist=0
        if j in (23,24):
            # Flash the fan to the camera on the catch and turn it edge on
            # during the recovery. Split the twist across two rings.
            snap=(f(4,10,17,29) if s=='BAIR' else f(3,8,14,24) if s=='DTILT' else
                  f(21,30,36,49) if s=='DSMASH' else 0)
            twist=(.35 if j==23 else 1)*(23+10*sin(wave-1)+39*snap+travel*(3+24*sin(phase-7.5)))
        if native and j in (15,18,23):join(j,back[i],rot[back[i]])
        else:join(j,back[i],ry(D*yaw)@rx(D*ang)@ry(D*twist))
    if not air or s=='USP_GROUND' and t<=7:
        # Carry any lift back along the tail so the fin cannot detach.
        points=surface()
        offset=0.
        for j in reversed(back[1:]):
            bottom=p[j,1]+np.min(points[j]@rot[j][1])
            offset=max(0.,2-bottom,.77*offset)
            p[j,1]+=offset
        floor=min(p[j,1]+np.min(points[j]@rot[j][1]) for j in (4,8,10,11))
        if floor<6:
            for j in (4,5,6,8,10,11,12,13):p[j,1]+=6-floor
            p[9,1]+=.53*(6-floor)
            p[7,1]+=.24*(6-floor)
    if spin:
        m=ry(D*spin)
        for j in range(1,25):p[j]=m@p[j];rot[j]=m@rot[j]
    if s.startswith('RAGE'):
        # Brace the jaw while the body and fins absorb each pressure pulse.
        # Keep the launch points aligned without stopping the neck or yaw.
        brace=f(6,10,34,41)
        correct=brace*np.array([0,.77*((258 if air else 209)-p[6,1]),.58*(839-p[6,2])])
        for j in (4,5,6,8,10,11,12,13):p[j]+=correct
        p[9]+=.7*correct
        p[7]+=.32*correct
        p[14]=p[6];rot[14]=rz(.59*t)*(.001+.998*f(8,10,34,37))
    elif s.startswith('BEAM'):
        p[14]=p[1]
        # Each crest spreads to a wider radius. Keep moving as the foam drains.
        swell=arc(7,16)+arc(15,24)
        radius=1.32+.24*swell+.19*ease(15,22,t)+.44*arc(22,36)
        height=.84+.62*swell+1.19*arc(23,36)
        rot[14]=ry(.36*t+.85*sin(.39*t))@np.diag([radius,height,radius])*(.001+.998*f(4,10,33,45))
    elif s.startswith('USP'):
        p[14]=p[1]
        height=.52+.54*ease(4,12,t)+.13*arc(12,23)
        radius=1.02+.4*arc(3,13)+.49*arc(11,25)+.36*arc(21,31)
        rot[14]=ry(.262*t+.32*sin(.57*t))@np.diag([radius,height,radius])*(.001+.998*f(2,7,22,32))
    return np.concatenate([np.stack(rot)@R,p[:,:,None]],axis=2)
