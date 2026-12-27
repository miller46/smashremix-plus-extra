"""Personality pass on the Base Human library. Keep authored contact and native clocks."""
import math
import bpy
from acting import R, V, T, world, between, ease, arc, sample

# Preparation, contact, recoil, settle. All clocks are native ticks.
HITS={'JAB_1':(4,7,13),'JAB_2':(6,10,18),'FTILT':(10,14,25),'FTILT_HIGH':(10,14,25),
      'FTILT_LOW':(10,14,25),'UTILT':(8,12,22),'DTILT':(9,14,25),'FSMASH':(14,18,34),
      'USMASH':(12,17,33),'DSMASH':(12,16,22),'DASH_ATTACK':(9,15,31),
      'NAIR':(6,12,26),'FAIR':(8,14,26),'BAIR':(7,13,26),'UAIR':(6,12,22),'DAIR':(10,18,34),
      'GRAB':(7,11,19),'THROW_F':(16,19,32),'THROW_B':(18,21,34)}


# The standing guard is high on this rig. Drive the limb toward a low opponent
# at the first active frame, then let the uppercut carry through overhead.
AIM={'JAB_1':(4,6,4,6,294),'JAB_2':(10,12,6,9,297),'GRAB':(10,12,7,9,279),
     'UTILT':(10,12,8,12,299),'USMASH':(10,12,12,16,284),
     'FTILT':(21,24,10,13,284),'FTILT_LOW':(21,24,10,13,190),
     'FSMASH':(21,24,14,17,292)}


def aim(a,slot,poses):
    from mathutils import Quaternion
    j,tip,on,stop,height=AIM[slot]
    rising=slot in ('UTILT','USMASH')
    turn=[]
    for t,p in enumerate(poses):
        lead=max(0,on-(6 if rising else 4))
        blend=between(t,lead,on)*between(t,stop if rising else stop+5,on if rising else stop)
        if not blend:continue
        if j!=21:
            p[2]=R(blend*(.56 if rising else .27 if slot=='GRAB' else .21))@p[2]
        w=world(a.profile,p)
        if t>=on and t<=(on if rising else stop):
            d=w[tip].translation-w[j].translation
            x=(46 if j==4 else -46)-w[j].translation.x if j!=21 else d.x
            reach=math.sqrt(max(0,d.length_squared-x*x))
            y=max(-.96*reach,min(.96*reach,height-w[j].translation.y))
            turn.append(d.rotation_difference(V((x,y,math.sqrt(reach**2-y**2)))))
    assert turn
    for t,p in enumerate(poses):
        blend=between(t,lead,on)*between(t,stop if rising else stop+5,on if rising else stop)
        if not blend:continue
        w=world(a.profile,p)
        delta=Quaternion().slerp(turn[max(0,min(len(turn)-1,t-on))],blend)
        m=delta.to_matrix().to_4x4()@w[j]
        m.translation=w[j].translation
        p[j]=w[j-1].inverted()@m


def style(a,slot,p,t,n):
    phase=math.tau*t/n
    wave=math.sin(phase)
    bounce=math.sin(phase*2)
    bell=math.sin(phase/2)**2
    pitch=yaw=roll=twist=flex=0.
    stretch=1.
    if slot in HITS:
        hit,late,rest=HITS[slot]
        punch=arc(t,[(0,0),(hit-2,-.58),(hit+1,1),(late,.71),(late+4,-.24),(rest,0)])
        if slot=='DSMASH' and t>=rest:
            punch=arc(t,[(22,0),(25,-1),(29,-.5),(36,.22),(42,0)])
        heavy='SMASH' in slot or slot in ('DASH_ATTACK','DAIR')
        pitch=(.39 if heavy else .23)*punch
        stretch+=punch*(.36 if heavy else .145)
        if slot in ('USMASH','UTILT','UAIR'):pitch*=-1.16
        if slot in ('BAIR','THROW_B'):yaw=-.76*punch
        if slot=='DTILT':pitch+=.34*bell
        roll=.1*math.sin(phase*2)*bell
        if not slot.startswith(('GRAB','THROW')):
            j=4 if slot in ('JAB_2','USMASH','UTILT','FAIR') else 10
            p[j]=p[j]@R(.31*punch,'Z')
            p[j+1]=p[j+1]@R(-.33*punch,'Z')
    elif slot in ('IDLE','MENU_WAIT','CROUCH_IDLE'):
        beats=2 if slot=='CROUCH_IDLE' else 4
        breath=math.sin(phase*beats)
        stretch+=.09*breath
        pitch=.13*math.sin(phase*beats-.4)+.05
        yaw=.17*wave
        flex=.13*breath
        if slot=='MENU_WAIT':
            # Counter the profile angle and check both sides of the room.
            yaw+=.68+.27*math.sin(2*phase)
            roll=-.14*math.sin(phase*3)
        if slot=='CROUCH_IDLE':pitch+=.24
        if slot=='IDLE':
            look=between(t,129,148)*between(t,194,179)
            stretch+=.39*look
            yaw-=.62*look
            roll-=.24*look
    elif slot in ('RUN','DASH','WALK_SLOW','WALK_MEDIUM','WALK_FAST'):
        speed=dict(WALK_SLOW=.4,WALK_MEDIUM=.58,WALK_FAST=.76,DASH=1,RUN=1)[slot]
        flex=.25*speed*wave
        pitch=speed*(.19*bounce-.26)
        stretch+=speed*(.135*bounce+.065*wave)
        roll=.15*wave
        for j,sign in [(6,1),(12,-1)]:
            p[j]=p[j]@R(.41*sign*wave,'Y')
    elif slot in ('TURN','RUN_TURN','RUN_BRAKE'):
        pitch=(.51 if slot=='RUN_BRAKE' else -.33)*math.sin(phase*1.5)*math.sin(phase/2)
        yaw=(.8 if slot!='RUN_BRAKE' else -.28)*wave
        stretch+=.26*bell
        flex=-.27*bell
    elif slot.startswith('LANDING') or slot in ('JUMP_SQUAT','CROUCH','CROUCH_END'):
        tuck=between(t,0,n) if slot=='CROUCH' else between(t,n,0) if slot=='CROUCH_END' else bell
        stretch-=.26*tuck
        pitch=.32*tuck
        flex=-.25*wave
    elif 'JUMP' in slot:
        stretch+=.35*wave
        pitch=-.44*wave
        roll=(.24 if slot.endswith('_B') else -.19)*bell
        flex=.32*wave
    elif slot.startswith('FALL'):
        stretch+=.21*wave
        pitch=.27*bounce
        flex=.31*wave
        if slot=='FALL_SPECIAL':
            stretch+=.2
            roll=.45*wave
            yaw=.35*bounce
            flex+=.58
    elif slot.startswith('ENTRY'):
        rise=between(t,18,45) if slot=='ENTRY_START' else 1
        stretch+=-.43*(1-rise)+.43*bounce*bell
        pitch=.4*wave
        flex=-.22*bounce
        yaw=.48*bell
    elif slot.startswith('MENU_') or slot=='TAUNT':
        if slot=='MENU_LOSE':
            pitch=.31+.14*bounce
            stretch-=.3+.11*wave
            yaw=.51
            roll=.17*wave
        elif slot=='MENU_VICTORY_2':
            # The worm scans the crowd independently of the suit.
            pitch=.58*bell
            yaw=.72+.7*math.sin(phase*3)*bell
            stretch+=.61*bell
            flex=.19*bounce
        else:
            pose=between(t,1,13)*between(t,n-3,n-15)
            yaw=.69 if slot!='TAUNT' else -.33*pose
            stretch+=.19*pose+.2*bounce
            pitch=.25*wave
            roll=-.2*pose
            if slot in ('MENU_SELECTED','TAUNT'):
                # Draw, toss up the muzzle and catch it on the way down.
                w=world(a.profile,p)
                start=w[10].translation
                wrist=a.reach(p,w[12].translation.lerp(start+V((-117,-62,114)),pose),amount=pose)
                gun=T(wrist+V((0,0,24)))@R(-2.58+.24*bounce)@T((41,-9,-4))
                p[14]=p[14].lerp(w[1].inverted()@gun,pose)
    if flex:
        for j,sign in [(4,1),(10,-1)]:
            p[j]=p[j]@R(sign*flex,'Y')
            p[j+1]=p[j+1]@R(-flex,'Z')
    # Stretch the visible column and compensate before rotating the head.
    # Limit non-uniform scaling to the neck so the brows stay readable.
    from mathutils import Matrix
    m=Matrix.Diagonal((1,stretch,1,1))
    p[7]=p[7]@R(pitch)@R(roll,'Z')@m
    p[8]=T((0,96-66/stretch,0))@R(yaw,'Y')@m.inverted()
    return p


def refine(a,slots,mode):
    assert mode=='style'
    for slot,b in slots.items():
        if slot.startswith(('USP_','DSP_','NSP_')):continue
        old=bpy.data.actions['JIM_'+slot]
        n=int(old.frame_range[1])
        start=int(old.frame_range[0])
        n-=start
        sample(a.rig,bpy.context.scene,old,start)
        poses=[]
        for t in range(n+1):
            bpy.context.scene.frame_set(start+t)
            poses.append(style(a,slot,a.locals(),t,n))
        if slot in AIM:aim(a,slot,poses)
        if b['loop']:poses[-1]=poses[0]
        ac=a.bake('SUIT_'+slot,poses,{m.name:m.frame for m in old.pose_markers})
        b['action']=ac.name
        print('Authored',slot,flush=True)
