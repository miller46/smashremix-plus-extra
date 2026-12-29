"""Body acting in native model space. +Z faces the opponent, +Y points up."""
from math import sin, cos, pi, tau, sqrt
import bpy
from mathutils import Vector as V, Matrix
from refine import Human
from scripts.ninja_gait_pose import X,Y,Z,rot,ease,mix,walk_foot,sprint_foot
from scripts.scorpion.pose import blend


def envelope(t,a,b,c,d):
    return ease((t-a)/(b-a))*ease((d-t)/(d-c))


def tween(a,b,t):
    return tuple(mix(x,y,t) for x,y in zip(a,b))


# Wrist goals relative to shoulders, outside, height and forward reach.
LEAD=(33,-124,154)
REAR=(51,-166,94)
FLOAT=((72,-71,135),(108,-125,23))
OVER=((43,185,95),(52,171,98))
LOW=((12,-209,69),(27,-208,67))
WIDE=((195,16,-73),(194,3,-80))
CLAP=((-68,-68,200),(-68,-68,200))
DOWN=((28,-194,85),(34,-195,-64))
GUARD=(LEAD,REAR)


class Actor(Human):
    def __init__(self,profile,rig):
        super().__init__(profile,rig)
        import skin
        self.feet={j:[] for j in (19,24)}
        for face in skin.collect(profile):
            j=face['joint']
            if j in self.feet:
                self.feet[j].extend(self.rest[j].to_3x3()@V(p) for p in face['vertices'])

    def frame(self, *, hands=GUARD, height=382, reach=0, lean=.42, yaw=-.46,
              head=.055, look=-.18, shift=0, bank=0, stride=None, air=0, tuck=0, reverse=1,
              palms=0,spread=0):
        self.deform={}
        hips=rot(Y,.43*yaw)@rot(Z,bank*.38)
        root=V((shift,height,-20+reach))
        legs=[]
        for i,s in enumerate((1,-1)):
            foot=19+5*i
            x,z,lift,pitch,toe=(101*s,94*s-22,0,0,.24*s)
            if stride is not None:
                x,z,lift,pitch,toe=stride[i]
            if air:
                lead=s*reverse
                z=mix(z,(115+40*tuck)*lead-40,air)
                x=mix(x,80*s,air)
                lift+=air*(35+60*tuck+(lead+1)*(32+37*tuck))
                pitch+=air*(.39-.33*lead+.13*tuck)
            r=rot(Y,toe)@rot(X,pitch)
            floor=.6-min((r@p).y for p in self.feet[foot])
            goal=V((x,floor+lift,z))
            d=goal-root-hips@(self.point[foot-3]-self.point[1])
            length=347
            root.y=min(root.y,root.y+d.y+sqrt(max(0,length**2-d.x*d.x-d.z*d.z)))
            # As the front ankle tucks toward hip level, steer that knee
            # upward. A horizontal guide would line up with the shin.
            lift_knee=.86*air*max(0,s*reverse)
            legs.append((foot,goal,r,V((s*.43,lift_knee,1))))
        self.place(1,hips,root)
        for foot,goal,r,pole in legs:
            self.solve(foot-3,foot-2,foot,goal,pole,r)
        self.place(2,rot(Z,bank)@rot(X,lean)@rot(Y,yaw))
        self.place(7,rot(Y,yaw*.46)@rot(X,lean*.68))
        self.place(8,rot(Y,look)@rot(X,head)@rot(Z,.32*bank))
        for j,s,wrist in ((4,1,hands[0]),(10,-1,hands[1])):
            x,y,z=wrist
            line=V((s*x,y,z))
            if line.length>225:
                line.length=225
            h=self.parent(j)@self.point[j]
            bend=V((s*.95,-.60,-.34))
            # Guide the elbow out of the chest and keep the fist in line with the radius.
            if bend.cross(line.normalized()).length<.21:
                bend=V((s*.45,-1,-.2))
            self.solve(j,j+1,j+2,h+line,bend,Matrix.Identity(3))
            wrist_rot=self.deform[j+1].to_3x3()
            if palms:
                # Fingers along +Z and slightly raised, thumb edges up. Turn both
                # palms in as the arms close, independently of forearm roll.
                aim=rot(Y,s*spread)@rot(X,-.33)@Matrix(((0,0,1),(0,-1,0),(1,0,0)))
                target=aim@self.rest[j+2].to_3x3().transposed()
                wrist_rot=wrist_rot.to_quaternion().slerp(target.to_quaternion(),palms).to_matrix()
            self.place(j+2,wrist_rot)
        return self.basis()

    def move(self,k,t,n):
        u=t/n
        a=tau*u
        if k in ('IDLE','MENU_WAIT'):
            b=sin(a*3)
            shrug=sin(a)**6
            return self.frame(height=382+7*b-4*shrug,lean=.42-.057*b+.046*shrug,
                yaw=(-.15 if k=='MENU_WAIT' else -.46)+.06*sin(a),shift=8*sin(a),
                head=.055+.062*shrug-.032*b,look=(-.06 if k=='MENU_WAIT' else -.18)-.06*sin(a),
                hands=((33+7*b,-124+10*b,154+9*shrug),(51-5*b,-166+14*b,94-23*shrug)))
        if k.startswith('CROUCH'):
            w=ease(u) if k=='CROUCH' else ease(1-u) if k=='CROUCH_END' else 1-.04*sin(a/2)**2
            return self.frame(height=382-118*w,lean=.42+.49*w,head=.055+.23*w,
                reach=-46*w,hands=(tween(LEAD,(45,-195,94),w),tween(REAR,(78,-174,61),w)))
        if k.startswith('WALK') or k in ('RUN','DASH','RUN_BRAKE'):
            walk=k.startswith('WALK')
            phase=2*u if walk else (t-16)/20 if k=='DASH' else t/20
            w=1 if walk or k=='RUN' else ease(t/8) if k=='DASH' else 1-ease(t/18)
            brake=sin(pi*u)**2 if k=='RUN_BRAKE' else 0
            stride=[]
            for i,s in enumerate((1,-1)):
                at=(phase+i*.5)%1
                if walk:
                    speed,lift={'WALK_SLOW':(3.2,20),'WALK_MEDIUM':(10,33),'WALK_FAST':(16,52)}[k]
                    z,h,p=walk_foot(at,n/2,speed/1.17,lift)
                else:
                    z,h,p=sprint_foot(at)
                    z*=.60
                    h*=.86
                stride.append(tween((s*101,94*s-22,0,0,.24*s),(s*72,z-20,h,p,.10*s),w))
            phase*=tau
            swing=cos(phase-.34)
            arm=64 if walk else 122
            hands=tuple(tween(rest,(49,-140-52*s*swing,59-arm*s*swing),w)
                        for s,rest in zip((1,-1),GUARD))
            return self.frame(height=382+w*(8-14*cos(phase*2-.41))-62*brake,
                lean=.42+(.06 if walk else .32)*w-.38*brake,shift=17*sin(phase)*w,
                bank=.064*sin(phase)*w,head=.055+.065*w-.08*brake,
                yaw=mix(-.46,-.12+.36*cos(phase),w),hands=hands,stride=stride)
        if k in ('TURN','RUN_TURN'):
            w=sin(pi*u)**2
            return self.frame(height=382-(70 if k=='RUN_TURN' else 28)*w,shift=26*w,
                lean=.42+.18*w,yaw=-.46+.69*sin(a)*w,look=-.18+.54*sin(a-.2)*w,
                hands=(tween(LEAD,(92,-152,86),w),tween(REAR,(83,-135,106),w)))
        if k=='JUMP_SQUAT':
            w=envelope(t,0,2.8,3,5)
            swing=ease((t-3)/2)
            return self.frame(height=382-96*w,lean=.42+.36*w,
                hands=tuple(tween(tween(start,end,swing),back,w)
                       for start,end,back in zip(GUARD,FLOAT,((83,-148,-76),(82,-160,-95)))))
        if 'JUMP' in k:
            w=envelope(t,0,8,10,n)
            double=k.startswith('AIR')
            up=1.0 if double else .71
            lift=self.frame(air=1 if double else ease(t/4),tuck=w,lean=.42-.28*w,head=.055-.31*w,
                hands=(tween(FLOAT[0],(57,up*192,81),w),tween(FLOAT[1],(75,-155,-72),w)))
            return blend(lift,self.move('FALL_AERIAL' if double else 'FALL',0,42),ease((t-n+8)/8))
        if k.startswith('FALL'):
            spread={'FALL':0,'FALL_AERIAL':.4,'FALL_SPECIAL':1}[k]
            b=sin(a)
            return self.frame(air=1,tuck=.11*b,lean=.42+.09*b+.12*spread,
                head=.055+.055*b+.20*spread,bank=.052*b,
                hands=(tween((72,-71+21*b,135),(95,53+38*b,134),spread),
                       tween((108,-125-18*b,23),(137,-42-33*b,-76),spread)))
        if k.startswith('LANDING'):
            depth={'LIGHT':48,'HEAVY':87,'NAIR':64,'FAIR':83,'BAIR':68,'UAIR':75,'DAIR':125,'SPECIAL':111}[k[8:]]
            w=(.36+.64*ease(u/.22))*ease((1-u)/.78)
            return self.frame(height=382-depth*w,lean=.42+.0039*depth*w,head=.055+.24*w,
                reach=-.22*depth*w,hands=(tween(LEAD,LOW[0],w),tween(REAR,LOW[1],w)))
        raise ValueError(k)

    def special(self,k,t,n):
        air=k.endswith('_AIR')
        if k.startswith('NSP'):
            draw=envelope(t,0,9,11,16)
            clap=envelope(t,11,16,20,35)
            follow=envelope(t,16,23,25,42)
            rebound=envelope(t,20,25,26,38)
            base=FLOAT if air else GUARD
            # Arc around the ribs, brake heel to heel, then bounce apart.
            sweep=ease((t-10)/6)
            hands=[]
            for q,w,p in zip(base,WIDE,CLAP):
                goal=tween(q,w,ease(t/9))
                x,y,z=tween(goal,p,sweep)
                z+=99*sin(pi*sweep)
                x+=42*sin(pi*sweep)
                hands.append(tween(tween((x,y,z),(88,-113,157),rebound),q,ease((t-25)/18)))
            return self.frame(hands=hands,height=382+29*draw-46*clap-24*follow,
                lean=.42-.40*draw+.30*clap+.16*follow,yaw=-.46*(1-clap)*(1-draw),
                reach=-28*draw+62*clap,head=.055-.17*draw+.17*clap,air=air,
                palms=envelope(t,0,8,26,39),spread=1.21*(1-sweep)+.52*rebound)
        if k.startswith('USP'):
            coil=envelope(t,0,4,5,9)
            rush=envelope(t,4,8,16,33)
            glide=ease((t-16)/(n-16))
            hands=(tween(tween(LEAD,LOW[0],coil),(113,-146,-74),rush),
                   tween(tween(REAR,(64,-195,42),coil),(-7,201,98),rush))
            pose=self.frame(air=max(air,ease((t-5)/4)),height=382-115*coil+49*rush,
                lean=.42+.35*coil-.52*rush,yaw=-.46+.99*rush,head=.055-.52*rush,
                bank=.18*rush,hands=hands,tuck=rush)
            return blend(pose,self.move('FALL_SPECIAL',0,52),glide)
        if k.startswith('DSP'):
            wind=envelope(t,0,9,10,16)
            drive=envelope(t,10,15,22,n)
            shock=envelope(t,15,19,20,31)
            base=FLOAT if air else GUARD
            hands=tuple(tween(tween(h,o,wind),low,drive) for h,o,low in zip(base,OVER,LOW))
            return self.frame(hands=hands,lean=.42-.69*wind+.64*drive-.12*shock,
                # When airborne the legs tuck under the hips. Leave room for
                # both knees rather than also squatting to the floor.
                height=382+27*wind-(34 if air else 139)*drive+16*shock,reach=39*drive,
                head=.055-.4*wind+.77*drive-.32*shock,air=air,tuck=drive,yaw=-.46+.4*drive)
        raise ValueError(k)


SPECIALS={'NSP_GROUND':(44,16,21),'NSP_AIR':(44,16,21),
          'USP_GROUND':(38,6,19),'USP_AIR':(38,6,19),
          'DSP_GROUND':(46,15,21),'DSP_AIR':(46,15,27)}


def author(mode,profile,rig,slots,key_clip):
    actor=Actor(profile,rig)
    for k in [*SPECIALS,'FALL_SPECIAL','LANDING_SPECIAL']:
        slots[k]=dict(action='HULK_'+k,loop=k=='FALL_SPECIAL')
    for k,b in slots.items():
        if mode=='clap' and not k.startswith('NSP'):
            continue
        old=bpy.data.actions.get(b['action'])
        labels={} if not old else {m.name:m.frame for m in old.pose_markers}
        if k in SPECIALS:
            n,on,off=SPECIALS[k]
            labels=dict(HIT_ON=on,HIT_OFF=off,END=n)
            if k.startswith('NSP'): labels.update(CALL=4,CONTACT=on,CLOSE=34)
            if k.startswith('USP'): labels['LAUNCH']=5
            f=actor.special
        elif k.startswith(('WALK','CROUCH','JUMP','AIR_JUMP','FALL','LANDING')) or k in (
                'IDLE','MENU_WAIT','RUN','DASH','RUN_BRAKE','TURN','RUN_TURN'):
            n={'FALL_SPECIAL':52,'LANDING_SPECIAL':18}.get(k) or int(old.frame_range[1])
            f=actor.move
        elif 'combat' in mode:
            from combat import performance
            n=int(old.frame_range[1])
            labels={
                'TAUNT':dict(CHEST_LEFT=11,CHEST_RIGHT=20,BELLOW=32,NEUTRAL=58,CANCEL=n),
                'MENU_SELECTED':dict(START=0,CHEST_LEFT=22,CHEST_RIGHT=40,BELLOW=64,END=n),
                'ENTRY_START':dict(START=0,RISE=9,BELLOW=33,END=n),
                'MENU_VICTORY_1':dict(START=0,WINDUP=14,FIST_HIGH=30,NEUTRAL=109,END=n),
                'MENU_VICTORY_2':dict(START=0,SMASH=40,ROAR=72,NEUTRAL=117,END=n)
            }.get(k,labels)
            f=lambda slot,t,length:performance(actor,slot,t,length,labels)
        else:
            continue
        print('Acting',k,n,flush=True)
        poses=[f(k,t,n) for t in range(n+1)]
        if old:
            bpy.data.actions.remove(old)
        action=key_clip(rig,b['action'],poses)
        for tag,tick in labels.items():
            action.pose_markers.new(tag).frame=tick
