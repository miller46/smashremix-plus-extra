"""Cartman's cutout rig. Y up, Z toward P2. The engine owns stage travel."""
from math import sin, cos, pi, tau, atan2, hypot
import bpy
from mathutils import Matrix,Vector as V
from refine import Human
from scripts.ninja_gait_pose import rot, X, Y, Z, ease, mix
from scripts.scorpion.source_contract import curves

LEFT=(253,235,171)
RIGHT=(-301,218,-22)
ARMS=(LEFT,RIGHT)
FEET=((110,0,62),(-110,0,-62))
AIR=((261,320,190),(-300,310,-104))
EXTRA={'NSP_GROUND':40,'NSP_AIR':40,'USP_GROUND':38,'USP_AIR':38,
       'DSP_GROUND':62,'DSP_AIR':62,'FALL_SPECIAL':52,'LANDING_SPECIAL':18}


def tween(a,b,t):
    return tuple(mix(x,y,t) for x,y in zip(a,b))


def arch(t,a,b,c,d):
    return ease((t-a)/(b-a))*ease((d-t)/(d-c))


class Cartman(Human):
    def frame(self, dy=0, z=0, pitch=0, bank=0, yaw=-.50, nod=.02, gaze=-.85,
              hands=ARMS, feet=FEET, tin=(0,210,0,0), club=0, puff=0, hop=0,
              turn=0, chin=0):
        self.deform={}
        spin=rot(Y,turn) if turn else None
        def part(j,xyz,r):
            if spin is not None and j!=1:
                xyz=spin@V(xyz)
                r=spin@r
            self.place(j,r,V(xyz))
        root=V((0,224+dy+hop,z))
        part(1,root,Matrix.Identity(3))
        # Roll up onto the hem when leaning instead of passing through the floor.
        coat=rot(Z,bank)@rot(X,pitch)@rot(Y,yaw)
        if not hasattr(self,'hem'):
            from source import faces,UNIT
            self.hem=[V((x*UNIT,(y-16)*UNIT,z*UNIT)) for j,pts,*_ in faces() if j==2
                      for x,y,z in pts if y<14]
        root.y=max(root.y,1-min((coat@p).y for p in self.hem))
        part(2,root,coat)
        head=root+coat@V((0,196+chin,0))
        part(8,head,rot(Z,bank*.7)@rot(Y,gaze)@rot(X,nod))
        for i,s in enumerate((1,-1)):
            x,h,f=feet[i]
            part(19+i*5,(x,55+h+hop,f),rot(Y,-.44+.22*s)@rot(X,h*.002*s))
            x,y,w=hands[i]
            pos=root+V((x,y-224,w))
            dx,dh,dz=pos-(root+coat@V((s*158,84,0)))
            # Each mitten carries its original short sleeve back toward the coat.
            theta=atan2(-s*dz,max(20,s*dx))
            part(6+6*i,pos,rot(Y,theta)@rot(Z,s*atan2(dh,hypot(dx,dz))))
        part(4,root+V(hands[1])-V((0,224,0)),rot(X,club))
        part(10,root+V(tin[:3])-V((0,224,0)),rot(X,tin[3]))
        part(5,(0,hop+dy+20-puff,-73),rot(X,.37))
        return {j['name']:self.inverse[i]@self.parent(i).inverted()@self.deform[i]@self.source[i]
                for i,j in enumerate(self.joints) if i in self.deform}

    def pose(self,k,t,n,m):
        u=t/n
        a=tau*u
        beat=sin(a)
        w=sin(pi*u)**2
        if k in ('IDLE','MENU_WAIT'):
            b=sin(a*3)
            glance=arch(u,.48,.56,.63,.74)
            return self.frame(dy=6*b,bank=.04*beat,yaw=-.50+.14*beat,
                gaze=(-.10 if k=='MENU_WAIT' else -.85)+.28*glance,
                nod=.02-.06*b+.18*glance,hands=((253,235+14*b,171),(-301,218-12*b,-22)))
        if k.startswith('WALK') or k in ('RUN','DASH','RUN_BRAKE'):
            walk=k.startswith('WALK')
            speed={'WALK_SLOW':.38,'WALK_MEDIUM':.58,'WALK_FAST':.8}.get(k,1)
            p=tau*(u*2 if walk else ((t-16 if k=='DASH' else t)/20))
            v=ease(t/9) if k=='DASH' else ease(1-u) if k=='RUN_BRAKE' else 1
            b=w if k=='RUN_BRAKE' else 0
            feet=[]; hands=[]
            for i,s in enumerate((1,-1)):
                lift=max(0,s*sin(p))
                feet.append(tween(FEET[i],(110*s,74*speed*lift,-135*speed*s*cos(p)),v))
                hands.append(tween(ARMS[i],(s*279,239-51*speed*s*cos(p),45+speed*s*150*cos(p)),v))
            return self.frame(dy=v*speed*(20*abs(sin(p))-7)-27*b,bank=.12*v*cos(p),
                yaw=-.5+v*(.18-.24*speed*cos(p)),pitch=.19*speed*v-.41*b,
                nod=.02+.10*v*speed*sin(2*p)-.26*b,hands=hands,feet=feet)
        if k in ('TURN','RUN_TURN'):
            return self.frame(bank=.15*beat,dy=-26*w,yaw=-.5+.87*beat,gaze=-.85+.75*beat,
                              pitch=.22*w,z=(-59 if k=='RUN_TURN' else 21)*w)
        if k.startswith('CROUCH') or k=='JUMP_SQUAT' or k.startswith('LANDING'):
            if k=='CROUCH': v=ease(u)
            elif k=='CROUCH_END': v=ease(1-u)
            elif k=='CROUCH_IDLE': v=1-.09*w
            elif k=='JUMP_SQUAT': v=arch(t,0,2.8,3,5)
            else: v=arch(u,-.15,.19,.2,1)*(.61 if k=='LANDING_LIGHT' else .96)
            return self.frame(dy=-38*v,pitch=.31*v,nod=.02+.27*v,z=-37*v,
                         hands=(tween(LEFT,(255,160,163),v),tween(RIGHT,(-244,154,109),v)))
        if k.startswith('FALL') or 'JUMP' in k:
            double='AIR' in k
            back=k.endswith('_B')
            q=arch(t,0,7,9,n) if 'JUMP' in k else 0
            panic=1 if 'SPECIAL' in k else .42 if double or 'AERIAL' in k else 0
            cycle=sin(a*(2 if panic else 1))
            hands=[(s*274,h+58*cycle*s+q*128+panic*76,f+40*beat) for s,(_,h,f) in zip((1,-1),AIR)]
            feet=[(s*108,64+31*s*beat+q*(72+41*s),s*(102+56*cycle)*(-1 if back else 1)) for s in (1,-1)]
            return self.frame(hands=hands,feet=feet,bank=.09*beat,pitch=.08*cycle-.21*q,
                              nod=.02+.17*panic+.09*beat-.35*q,gaze=-.85+.27*q)
        return performance(self,k,t,n,m)


def key(rig,name,frames):
    action=bpy.data.actions.new(name)
    action.use_fake_user=True
    rig.animation_data.action=action
    values={}
    for part in frames[0]:
        bone=rig.pose.bones[part]
        r=[]
        for frame in frames:
            m=frame[part]
            r.append(m.to_euler('XYZ',r[-1]) if r else m.to_euler('XYZ'))
        for prop,samples in [('rotation_euler',r),('location',[p[part].translation for p in frames])]:
            values[bone.path_from_id(prop)]=samples
            bone.keyframe_insert(prop,frame=0,group=part)
    for c in curves(action):
        pts=[q for i,v in enumerate(values[c.data_path]) for q in (i,v[c.array_index])]
        c.keyframe_points.add(len(frames)-1)
        c.keyframe_points.foreach_set('co',pts)
        for point in c.keyframe_points: point.interpolation='LINEAR'
        c.update()
    rig.animation_data.action=None
    return action


def author(profile,rig,slots,full):
    actor=Cartman(profile,rig)
    rig.animation_data.action=None
    if full:
        for k in EXTRA: slots[k]=dict(action='CARTMAN_'+k,loop=k=='FALL_SPECIAL')
    for k,b in slots.items():
        old=bpy.data.actions.get(b['action'])
        labels={} if not old else {m.name:m.frame for m in old.pose_markers}
        n=EXTRA[k] if k in EXTRA else int(old.frame_range[1])
        b['action']='CARTMAN_'+k
        if not full and not k.startswith(('WALK','CROUCH','JUMP','AIR_JUMP','FALL','LANDING')) and k not in (
             'IDLE','MENU_WAIT','DASH','RUN','RUN_BRAKE','TURN','RUN_TURN'):
            old.name=b['action']
            continue
        if k.startswith('NSP'): labels=dict(HIT_ON=13,HIT_OFF=19,END=n)
        if k.startswith('USP'): labels=dict(LAUNCH=5,HIT_ON=6,HIT_OFF=19,END=n)
        if k.startswith('DSP'): labels=dict(LIFT=6,GULP=26,FLEX=35,END=n)
        if k=='FSMASH': labels=dict(CHARGE_READY=10,HIT_ON=14,HIT_OFF=20,END=n)
        if k=='USMASH': labels=dict(CHARGE_READY=8,HIT_ON=11,HIT_OFF=19,END=n)
        if k=='DSMASH': labels=dict(CHARGE_READY=8,HIT_ON=12,HIT_OFF=31,END=n)
        if k=='TAUNT' or k.startswith('MENU_') or k.startswith('ENTRY'): labels=dict(START=0,END=n)
        frames=[actor.pose(k,t,n,labels) for t in range(n+1)]
        if k=='JAB_2':
            start=performance(actor,'JAB_1',12,20,dict(HIT_ON=4,HIT_OFF=7))
            for t in range(4):
                frames[t]={key:start[key].lerp(v,ease(t/4)) for key,v in frames[t].items()}
        if k in ('JUMP_F','JUMP_B'):
            start=actor.frame()
            for t in range(4):
                frames[t]={key:start[key].lerp(v,ease(t/4)) for key,v in frames[t].items()}
        if b['loop']: frames[-1]=frames[0]
        if old: bpy.data.actions.remove(old)
        action=key(rig,b['action'],frames)
        for name,tick in labels.items(): action.pose_markers.new(name).frame=tick

def performance(actor,k,t,n,m):
    u=t/n
    a=tau*u
    w=sin(pi*u)**2
    air=k.endswith('_AIR') or k in ('NAIR','FAIR','BAIR','UAIR','DAIR')
    base=AIR if air else ARMS
    feet=((105,60,106),(-105,58,-104)) if air else FEET
    def reach(pair,v):
        return tuple(tween(x,y,v) for x,y in zip(base,pair))
    if k.startswith('DSP'):
        lift=arch(t,0,9,28,35)
        eat=arch(t,8,19,24,31)
        gulp=arch(t,20,26,27,33)
        flex=arch(t,27,35,49,n)
        bounce=sin((t-35)*.56)*flex
        tin=tween((0,145,269,0),(-85,254,337,-.08),lift)
        tin=tween(tin,(-142,370+54*gulp,261,-1.18-.24*gulp),eat)
        grip=((tin[0]+106,tin[1]-18,tin[2]-23),(tin[0]-102,tin[1]-20,tin[2]-52))
        hands=tuple(tween(tween(b,g,lift),(s*131,441+28*bounce,s*337),flex)
                    for s,b,g in zip((1,-1),base,grip))
        return actor.frame(dy=-26*lift+18*gulp+12*flex+7*bounce,pitch=.1*lift-.21*flex,
                 nod=.02+.18*lift-.57*eat-.11*flex,gaze=-.85+.34*lift-.57*flex,
                 yaw=-.5+.25*lift-.62*flex,tin=tin,hands=hands,feet=feet)
    if k.startswith('NSP'):
        draw=arch(t,0,8,9,14)
        snap=arch(t,9,14,17,32)
        follow=arch(t,15,20,23,33)
        club=-.74*draw+1.46*snap+.54*follow
        hand=tween(tween(base[1],(-236,454,71),draw),(-85,268-79*follow,361),snap)
        return actor.frame(dy=19*draw-29*snap,z=-45*draw+61*snap,
               pitch=-.18*draw+.27*snap,gaze=-.85+.47*snap,nod=.02+.24*follow,
               hands=(tween(base[0],(203,194,-66),snap),hand),club=club,feet=feet)
    if k.startswith('USP'):
        coil=arch(t,0,4,5,8)
        blast=arch(t,4,8,15,31)
        hands=reach(((148,435,297),(-160,415,-286)),blast)
        feet=tuple(tween(f,(s*160,104,153*s),blast) for s,f in zip((1,-1),feet))
        result=actor.frame(dy=-33*coil+24*blast,nod=.02+.31*coil-.48*blast,bank=.09*blast,
               pitch=.21*coil-.17*blast,hands=hands,puff=95*blast+17*sin(t),feet=feet)
        return {b:v.lerp(actor.pose('FALL_SPECIAL',0,52,{})[b],ease((t-21)/17))
                for b,v in result.items()} if t>21 else result
    if k=='FSMASH':
        # Let the parka hit first. Brace on the leading shoe, then rock back on the heels.
        load=arch(t,0,9,10,15)
        slam=arch(t,10,15,18,31)
        recoil=arch(t,20,30,31,n)
        brace=arch(t,8,14,24,39)
        ft=(tween(FEET[0],(116,0,236),brace),tween(FEET[1],(-116,0,17),brace))
        hands=tuple(tween(tween(h,(s*246,197,211),load),(s*240,305,-225),slam)
                    for h,s in zip(ARMS,(1,-1)))
        return actor.frame(z=-104*load+206*slam-39*recoil,pitch=.42*load-.59*slam+.28*recoil,
              nod=.02+.36*load-.28*slam+.31*recoil,yaw=-.50+.3*slam,
              gaze=-.85-.25*slam,chin=-27*load,feet=ft,hands=hands)
    if k=='USMASH':
        # Hide his chin, then drive the hat up in a front-to-back arc.
        coil=arch(t,0,7,8,13)
        lift=arch(t,8,14,15,24)
        snap=arch(t,10,16,17,26)
        settle=arch(t,19,25,26,n)
        tuck=arch(t,4,9,18,32)
        ft=tuple(tween(f,(s*117,28,118*s),lift) for s,f in zip((1,-1),FEET))
        return actor.frame(pitch=.64*coil+.48*lift-.84*snap+.27*settle,
              nod=.02+.81*coil-.89*snap+.39*settle,chin=-66*coil+14*lift-20*settle,
              gaze=-.85-.21*lift,z=-26*coil+117*lift-22*settle,hop=105*lift,
              hands=reach(((262,141,-104),(-263,164,-161)),tuck),feet=ft)
    if k=='DSMASH':
        # Wind against the sweep. Keep the soles extended for two full revolutions.
        wind=arch(t,0,7,8,12)
        kick=arch(t,8,12,30,38)
        brake=arch(t,30,34,35,n)
        angle=-.81*wind+2*tau*max(0,min(1,(t-12)/18))+.62*brake
        ft=tuple(tween(f,(s*38,44,368*s),kick) for s,f in zip((1,-1),FEET))
        return actor.frame(turn=angle,feet=ft,pitch=.32*wind-.095*kick+.22*brake,
             chin=-37*kick-24*wind,bank=.11*wind-.12*brake,
             nod=.02+.33*wind+.10*kick+.20*brake,
             hands=reach(((244,331,128),(-245,344,-145)),kick))
    if k in ('GRAB','GRAB_PULL','THROW_F','THROW_B'):
        caught=((113,241,307),(-63,236,335))
        held=((105,237,304),(-59,257,341))
        hands=caught
        slide=55
        high=0
        if k=='GRAB':
            slide*=arch(t,0,7,10,n)
            hands=reach(caught,slide/55)
        elif k=='GRAB_PULL':
            hands=tuple(tween(x,y,ease(u)) for x,y in zip(caught,held))
            slide=55-49*ease(u)
        else:
            back=k.endswith('_B')
            release=m['RELEASE']
            high=arch(t,1,release-4,release-3,release+4)
            heave=arch(t,release-5,release,release+2,n)
            rest=ease((t-release-2)/(n-release-2))
            slide=mix(6,0,rest)+(-59 if back else 101)*heave
            hands=tuple(tween(tween(tween(h,(s*96,597,120),high),
                    (s*109,417,-306) if back else (s*81,281,377),heave),b,rest)
                    for h,b,s in zip(held,ARMS,(1,-1)))
        return actor.frame(z=slide,dy=-.22*abs(slide)+34*high,
                 pitch=.002*slide-.22*high,nod=.02-.43*high,hands=hands)
    if 'HIT_ON' in m:
        on,off=m['HIT_ON'],m['HIT_OFF']
        draw=arch(t,0,on*.6,on*.63,on+.5)
        hit=arch(t,on*.59,on+1,off-1,n-4)
        follow=arch(t,on,off+2,off+3,n)
        angle={'FTILT_HIGH':132,'FTILT_LOW':-93}.get(k,0)
        h=(LEFT,(-272,212,-117))
        d,z,p,nod,bank=0,47,.23,.20,0
        if k.startswith('FTILT') or k.startswith('JAB'):
            jab=k.startswith('JAB')
            side=1 if k=='JAB_2' else 0
            h=list(ARMS)
            h[side]=((1-2*side)*73,215+angle,353 if jab else 401)
            d=-16
            z=49 if jab else 78
            bank=.13*(1-2*side)
        elif k=='DTILT':
            # Kick into the shin, leaving the trailing boot on the ground.
            feet=(tween(FEET[0],(22,129,359),hit),FEET[1])
            h=((243,181,72),(-279,316,-85))
            d,z,p,nod=-26,0,-.24,.26
        elif k in ('UTILT','UAIR'):
            h=((117,596,266),(-72,568,-222) if k!='UTILT' else RIGHT)
            d,z,p,nod=9,29,-.16,-.51
        elif k in ('FAIR','DASH_ATTACK'):
            h=((252,231,-150),(-281,210,-112))
            d,z,p,nod=-18,94,.55,.57
        elif k=='NAIR':
            h=((73,227,365),(-64,221,-372))
            bank=.2
        elif k=='BAIR':
            h=((240,312,167),(-267,344,92))
            d,z,p,nod=3,-134,.6,.35
        elif k=='DAIR':
            h=((188,390,212),(-216,392,-207))
            feet=tuple(tween(f,(s*82,0,s*31),hit) for s,f in zip((1,-1),feet))
            d,z,p,nod=-46,0,-.13,.37
        else: raise ValueError(k)
        hands=tuple(tween(tween(b,(s*307,266,-45),draw),end,hit)
                    for b,s,end in zip(base,(1,-1),h))
        return actor.frame(dy=d*hit-29*draw,z=z*hit-28*draw,pitch=p*hit-.15*draw,
                nod=.02+nod*hit+.09*follow,bank=bank*hit,yaw=-.50+.24*hit,
                hands=hands,feet=feet)
    if k=='MENU_LOSE':
        return actor.frame(dy=-26+6*sin(a),pitch=.23,nod=.43+.09*sin(a),gaze=-.06,
                           hands=((263,128,144),(-271,136,112)))
    if k.startswith('ENTRY'):
        v=arch(t,0,14,53,82) if k=='ENTRY_START' else w*.34
        f=sin(a*3)*v
        return actor.frame(dy=14*f,bank=.16*f,pitch=.11*v,gaze=-.85+.73*v,nod=.02-.18*v,
             feet=((110,49*max(0,f),62+58*f),(-110,49*max(0,-f),-62-58*f)),
             hands=reach(((303,381+49*f,65),(-315,389-49*f,33)),v))
    if k=='TAUNT' or k.startswith('MENU_'):
        v=arch(u,0,.18,.74,1)
        poke=sin(3*a)*v
        flex=k in ('MENU_SELECTED','MENU_VICTORY_1')
        if flex:
            pair=((322,436+poke*55,27),(-313,454-poke*55,66))
        elif k=='TAUNT':
            pair=((92,384+53*poke,336),(-267,217,107))
        else:
            pair=((136,185+55*poke,247),(-137,191-55*poke,222))
        return actor.frame(dy=12*poke,bank=.13*poke,pitch=-.17*v if flex else .08*v,
               gaze=(-.85+.32*v if k=='TAUNT' else -.10+.32*poke),nod=.02+.13*poke-.22*v,
               hop=67*abs(poke) if k=='MENU_VICTORY_1' else 0,hands=reach(pair,v))
    raise ValueError(k)
