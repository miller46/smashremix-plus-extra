"""Optimus-specific upper body choreography over the Base Human footwork clocks."""
import math
import bpy
from math import sin,cos,pi,tau
from mathutils import Matrix,Vector as V
from scene import sample,PROFILE,key_clip
from refine import Human
from scripts.ninja_gait_pose import rot,ease,X,Y,Z
from scripts.scorpion.pose import blend

def pulse(t,a,b,c,d):
    return ease((t-a)/(b-a))*ease((d-t)/(d-c))

class Leader(Human):
    def arms(self,side,offset,direction,up=Y):
        j=4 if side==1 else 10
        target=self.parent(j)@self.point[j]+V(offset)
        x=V(direction).normalized()
        z=x.cross(-up).normalized()
        y=z.cross(x)
        hand=Matrix((x,y,z)).transposed()@self.rest[j+2].to_3x3().inverted()
        self.solve(j,j+1,j+2,target,V((side*.81,-1,-.5)),hand)

    def ready(self,lower,yaw=-.74,lean=.07,look=-.35,nod=0,left=None,right=None,swing=0,level=False):
        self.deform={1:self.world(lower)[1]}
        self.place(2,rot(Y,yaw)@rot(X,lean) if level else rot(X,lean)@rot(Y,yaw))
        self.place(7,rot(X,.35*lean)@rot(Y,yaw*.5))
        self.place(8,rot(Y,look)@rot(X,nod))
        for s,override in ((1,left),(-1,right)):
            if override is None:
                self.arms(s,(s*46,-163+14*s+32*s*swing,76+27*s+60*s*swing),(s*.12,-.65,.9))
            else:self.arms(s,*override)
        result=self.basis()
        for key in lower:
            if key.startswith(('hip.','thigh.','shin.','ankle.','foot.')):result[key]=lower[key]
        return result

    def slam(self,t):
        # Open the shoulders on the charge. Both fists arrive together,
        # with feet fixed and the center of mass dropping between them.
        load=pulse(t,0,7,10,15)
        impact=pulse(t,9,15,18,40)
        follow=pulse(t,15,19,21,31)
        weight=pulse(t,0,7,28,45)
        lower=blend(self.base,self.squat,.20*load+impact)
        angle=-.34+1.78*load-.66*impact
        span=174+42*impact-36*load
        def sweep(s):
            return ((-26,span*sin(angle),s*span*cos(angle)),
                    (0,sin(angle),s*cos(angle)),V((0,cos(angle),-s*sin(angle))))
        pose=self.ready(lower,-1.16-.29*impact,.07-.21*load+.67*impact,
            -.6,.49*impact-.28*load,left=sweep(1),right=sweep(-1),level=True)
        stance=self.world(self.base)
        self.world(blend(self.guard,pose,weight))
        # Move both hip guides with the pelvis before solving the legs.
        # Otherwise the IK uses stale hip positions and sinks both soles.
        shift=Matrix.Translation(V((0,-106*impact+19*follow,40*impact)))
        for joint in self.deform:
            if joint:self.deform[joint]=shift@self.deform[joint]
        for j,s in ((19,1),(24,-1)):
            foot=stance[j]@self.point[j]
            for k in range(j-3,j+1):self.deform.pop(k,None)
            self.solve(j-3,j-2,j,foot,V((s*(.48+.74*impact),.05+.82*impact,1)),stance[j].to_3x3())
        return blend(self.guard,self.basis(),pulse(t,0,6,36,48))

    def truck(self,t=0,ram=False):
        # Fold the skeleton inside the cab and rail rather than leaving upright
        # head and shin hurtboxes above a low vehicle.
        self.deform={}
        pitch=(.095*pulse(t,0,3,4,8)-.058*pulse(t,4,8,14,21)) if ram else 0
        self.place(1,rot(X,pitch),V((0,200+2*sin(t*tau/32),0)))
        self.place(2,rot(X,1.13))
        self.place(7,rot(X,1.2))
        self.place(8,rot(X,.42))
        for side,j,h in ((1,4,16),(-1,10,21)):
            self.solve(j,j+1,j+2,V((side*81,122,206)),V((side*.45,0,1)),rot(X,-1.4))
            self.solve(h,h+1,h+3,V((side*65,71,-310)),V((side*.42,.7,-.5)),rot(X,1.2))
        return self.basis()

    def pose(self,k,t,n,old):
        p=t/n
        w=tau*p
        g=self.guard
        if k in ('IDLE','MENU_WAIT'):
            b=sin(w*3)
            a=sin(w)**6
            return self.ready(old,yaw=(-.32 if k=='MENU_WAIT' else -.74)+.035*b,lean=.07+.028*b,
                look=(-.12 if k=='MENU_WAIT' else -.35)+.22*a*(1 if p<.5 else -1),nod=.06*a-.036*b,swing=.07*b)
        if k.startswith('WALK') or k in ('DASH','RUN','RUN_TURN','RUN_BRAKE','TURN'):
            run=k in ('DASH','RUN','RUN_TURN','RUN_BRAKE')
            u=(1 if k=='RUN' else ease(t/7) if k=='DASH' else ease((n-t)/14) if k=='RUN_BRAKE' else .7 if run else .4)
            stride=(t-n if k=='DASH' else t)*tau/20 if run else w*2
            turn=sin(w)*.72 if 'TURN' in k else 0
            return self.ready(old,-.74+.36*u+.21*u*cos(stride)+turn,.07+.35*u-(.3*sin(p*pi) if k=='RUN_BRAKE' else 0),
                -.35+turn,.07*u,swing=-u*cos(stride-.31))
        if k.startswith('CROUCH') or k.startswith('LANDING') or k=='JUMP_SQUAT':
            d=1 if k=='CROUCH_IDLE' else ease(p) if k=='CROUCH' else ease(1-p) if k=='CROUCH_END' else sin(pi*p)
            return self.ready(old,lean=.07+.49*d,nod=.10*d,
                left=((40,-149+120*d,103+46*d),(0,-.65+.98*d,.9)))
        if k=='DRIVE':return self.truck(t)
        if k=='RAM':return self.truck(t,True)
        if k in ('FOLD','UNFOLD'):
            u=t if k=='FOLD' else (n-t)*11/(n-6)
            pose=blend(blend(g,self.tuck,ease(u/7)),self.truck(),ease((u-6)/5))
            if (k=='FOLD' and t<11) or (k=='UNFOLD' and t>=6):
                world=self.world(pose)
                floor=min((world[j]@v).y for j,v in self.support)
                if floor<0:
                    lift=Matrix.Translation(V((0,-floor+.6,0)))
                    pose['pelvis']=self.inverse[1]@lift@self.source[1]@pose['pelvis']
            return pose
        if k=='TAUNT':
            press=pulse(t,3,15,43,56)
            nod=pulse(t,16,23,25,34)
            lift=pulse(t,9,16,17,23)
            pose=self.ready(self.base,-.10,.05,-.65,.24*nod-.06*press,
                right=((-62,21+48*lift-12*nod,199),(0,.03,1)))
            return blend(g,pose,press)
        if k=='AXE':
            wind=pulse(t,0,9,11,17)
            chop=pulse(t,10,16,22,36)
            a=1.6*wind-.65*chop
            return blend(g,self.ready(self.base,-.6-.44*wind+1.24*chop,.05+.41*chop,-.20,.19*chop,
                right=((-43,196*sin(a),196*cos(a)),(0,sin(a),cos(a)),
                       V((0,cos(a),-sin(a))))),pulse(t,0,7,25,n))
        if k=='BOOST':
            coil=pulse(t,0,4,5,8)
            reach=pulse(t,4,9,17,30)
            drive=pulse(t,6,12,15,28)
            preload=self.ready(self.squat,-1.1,.81,-.2,-.48,
                right=((-35,-160,-70),(0,-1,-.4),Z),left=((26,51,177),(0,.43,1)))
            base=blend(self.fall,self.base,.75*drive)
            pose=self.ready(base,.05+.65*drive,-.36+.30*drive,-.26,-.65+.25*drive,
                right=((-27,186+25*drive,50-44*drive),(0,1,.17),-Z),
                left=((36,-142,-135+66*drive),(0,-1,-.52),Z))
            return blend(blend(g,preload,coil),blend(self.fall,pose,reach),ease((t-4)/4))
        if k=='DSMASH':return self.slam(t)
        if k=='FALL_SPECIAL':return self.ready(old,lean=.31,nod=.34,swing=.17*sin(w))
        if k in ('ENTRY_START','ENTRY_END','MENU_SELECTED','MENU_VICTORY_1','MENU_VICTORY_2','MENU_LOSE'):
            if k=='ENTRY_START':return blend(self.crouch,g,ease((t-12)/38))
            if k=='ENTRY_END':return self.ready(self.base,look=-.35-.38*sin(pi*p)**2)
            lose=k=='MENU_LOSE'
            high=k=='MENU_VICTORY_2'
            raised=((-61,169,70),(0,1,.3),-Z)
            heart=((112,-45,134),(.9,.15,.24))
            pose=self.ready(self.base,-.12,.04,-.17,.32+.04*sin(w) if lose else .23*pulse(t,19,34,43,60)-.14*high,
                right=raised if high else heart,left=((34,-187,36),(0,-.9,.2)) if not lose else ((-87,-80,138),(-1,.3,.2)))
            if lose:
                # Hands come together briefly, then part between claps.
                clap=sin(w)**4
                return self.ready(self.base,-.12,.08,-.17,.23+.1*clap,
                    left=((-39-51*clap,-78,137),(-.14,.44,1)),
                    right=((39+51*clap,-78,137),(.14,.44,1)))
            return blend(g,pose,pulse(t,0,20,87,119) if k=='MENU_SELECTED' else ease(t/24))
        if k=='DTILT':
            # A low right-hand scoop. Keep both feet under the cab.
            reach=pulse(t,3,10,13,26)
            pose=self.ready(self.squat,.75*reach,.56+.63*reach,-.27,.54*reach,
                right=((-16,-161,145),(.15,-.46,1)),left=((59,-129,-87),(0,-1,-1)))
            return blend(g,pose,pulse(t,0,8,17,n))
        if k=='FSMASH':
            # Wind into the back hip, then bring the entire grille through the target.
            wind=pulse(t,0,8,10,14)
            drive=pulse(t,9,14,17,34)
            base=blend(self.base,self.squat,.76*wind+.29*drive)
            pose=self.ready(base,-.59-.47*wind+1.49*drive,.06-.16*wind+.68*drive,-.29,.19*drive,
                right=((-41,-86+122*wind,91-173*wind+111*drive),(0,-.34,1)),
                left=((42,-143+98*wind,52+86*wind-136*drive),(0,-.68,.74)))
            return blend(g,pose,pulse(t,0,7,26,n))
        if k in ('JAB_1','JAB_2','USMASH','UTILT','UAIR','FAIR','DASH_ATTACK'):
            start,hold={'JAB_1':(4,6),'JAB_2':(6,9),'FSMASH':(14,17),'USMASH':(12,16),
                'UTILT':(8,12),'UAIR':(6,11),'FAIR':(8,13),'DASH_ATTACK':(8,13)}[k]
            side=1 if k=='JAB_1' else -1
            air=k in ('UAIR','FAIR')
            base=self.air_tuck if k=='FAIR' else old if air or k=='DASH_ATTACK' else self.base
            up=k in ('USMASH','UTILT','UAIR')
            load=sin(pi*min(t/(start+1),1))**2
            punch=pulse(t,start*.38,start,hold,n-3)
            reach=145+72*punch-49*load
            a=(1.18 if up else -.74 if k=='FAIR' else -.52 if k=='DASH_ATTACK' else -.42)*punch+(.9 if k=='FAIR' else -.34)*load
            aim=((side*24,reach*sin(a),reach*cos(a)),(0,sin(a),cos(a)),V((0,cos(a),-sin(a))))
            pose=self.ready(base,-.42+side*(.48*load-.98*punch),.13+.29*punch*(not up)-.13*load,
                -.21,.18*punch if not up else -.36*punch,left=aim if side==1 else None,right=aim if side==-1 else None)
            return blend(old if air else g,pose,pulse(t,0,start*.55,hold+1,n))
        if k.startswith('FALL') or 'JUMP' in k:
            return self.ready(old,-.44+.17*sin(w),.15+.09*cos(w),-.35,.13*cos(w),swing=.54*sin(w))
        if k.startswith(('THROW','GRAB')):
            # Preserve the wrist capture and victim release route on the native clock.
            old['head']=old['head']@Matrix.Rotation(.17*sin(pi*p),4,'X')
            return old
        # Retain the lead leg and follow-through for the sweep and flying kicks.
        fixed=self.ready(old,lean=.19+.27*sin(p*pi),swing=.4*sin(w))
        for key in old:
            if key.startswith(('hand.','upper_arm.','forearm.')):old[key]=fixed[key]
        return old

def direct(rig,slots):
    sc=bpy.context.scene
    hero=Leader(PROFILE,rig)
    def old(k,t):return sample(rig,sc,bpy.data.actions['BASE_'+k],t)
    from armor import triangles
    hero.support={(r['joint'],(hero.rest[r['joint']]@V(point)).freeze())
                  for r in triangles(PROFILE,'Robot') if r['joint'] in (17,19,22,24)
                  for point in r['vertices']}
    hero.base=old('IDLE',0)
    hero.squat=old('CROUCH_IDLE',0)
    hero.air_tuck=old('JUMP_F',6)
    hero.guard=hero.ready(hero.base)
    hero.fall=hero.ready(old('FALL',0),lean=.31,nod=.34)
    hero.crouch=hero.ready(old('CROUCH_IDLE',0),lean=.56)
    hero.tuck=hero.ready(old('CROUCH_IDLE',0),yaw=-.15,lean=.92,nod=.84,
        right=((-32,-180,4),(0,-1,.3)),left=((32,-180,4),(0,-1,.3)))
    additions={'DRIVE':32,'RAM':28,'FOLD':36,'UNFOLD':18,'AXE':40,'BOOST':34,'FALL_SPECIAL':42,'LANDING_SPECIAL':14}
    for k in additions:slots[k]=dict(loop=k in ('DRIVE','FALL_SPECIAL'))
    for k,row in slots.items():
        src={'FALL_SPECIAL':'FALL','LANDING_SPECIAL':'LANDING_HEAVY'}.get(k,k)
        orig=bpy.data.actions.get('BASE_'+src)
        n=additions[k] if k in additions else int(orig.frame_range[1])
        frames=[hero.pose(k,t,n,old(src,round(t*orig.frame_range[1]/n)) if orig else None) for t in range(n+1)]
        if row['loop']:frames[-1]=frames[0]
        row['action']='PRIME_'+k
        act=key_clip(rig,row['action'],frames)
        if k=='DSMASH':
            for label,tick in [('CHARGE_READY',8),('HIT_ON',15),('HIT_OFF',20)]:
                act.pose_markers.new(label).frame=tick
        elif orig and src==k:
            for m in orig.pose_markers:act.pose_markers.new(m.name).frame=m.frame
        print('acted',k,flush=True)
