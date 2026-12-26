"""P8b review pass. Keep the actual ball, original skeleton and common action clocks."""
from math import pi,cos,sin
from mathutils import Vector as V,Matrix
import bpy
from scripts.rodman.foundation import shooting as shot,stance
from scripts.rodman.finish.motion import body,gate,neutral,descent,move,GUARD
from scripts.rodman.finish.contact import sequence,plant,blend
from scripts.rodman.signature_data import TIMINGS
from scripts.blitz_humanoid.rig import runtime_world_matrices
from .timing import KIT

SCALE=1.85
GRIP=shot.GRIP*SCALE

def basketball(rig,profile):
    obj=bpy.data.objects['Rodman_basketball']
    hand=rig.data.bones['hand.R'].head_local
    for v in obj.data.vertices:
        v.co=hand+(v.co-hand)*SCALE
    conv=Matrix(profile['authoring_to_runtime']).to_4x4()
    obj['native_hand_grip']=list(runtime_world_matrices(profile)[12].inverted()@conv@(hand+GRIP))
    obj.data.update()

def jab(r,k,t,n):
    idle=neutral(r)
    def load(hands,turn,lean,down,forward,bank=.0):
        return body(r,hands=hands,hips=(.005,-forward,-down),yaw_=turn,lean=lean,bank=bank)
    # Open hand strip, opposing cross, and a shoulder-led check with a rising palm.
    left=load(((.161,-.899,.876),(-.354,-.377,1.384)),-.661,.579,.251,.085,.117)
    check=load(((.371,-.488,1.26),(-.315,-.292,1.45)),-.29,.252,.178,.014)
    if k=='JAB_1':
        s=load(((.423,-.627,1.17),(-.403,-.284,1.29)),-.329,.306,.241,-.042)
        finish=load(((.036,-.82,1.018),(-.421,-.173,1.363)),-.84,.422,.24,.067)
        value=sequence(t,(0,idle),(2,s),(5,left),(7,finish),(10,check),(n,idle))
    elif k=='JAB_2':
        s=load(((.259,-.408,1.371),(-.353,-.284,1.042)),-.642,.304,.237,-.05)
        cross=load(((.304,-.312,1.422),(-.056,-.956,1.056)),.49,.5,.247,.107,-.119)
        follow=load(((.414,-.197,1.336),(.068,-.902,1.367)),.67,.397,.193,.087,-.063)
        value=sequence(t,(0,idle),(2,s),(6,cross),(8,follow),(12,check),(n,idle))
    else:
        coil=load(((.31,-.353,.951),(-.312,-.343,.819)),-.418,.428,.31,-.073)
        drive=load(((.203,-.977,1.223),(-.169,-.961,1.021)),-.02,.529,.195,.14)
        high=load(((.238,-.871,1.575),(-.19,-.893,1.512)),.092,.31,.12,.134)
        end=load(((.519,-.508,1.328),(-.465,-.437,1.36)),.035,.171,.152,.052)
        value=sequence(t,(0,idle),(4,coil),(6,coil),(9,drive),(12,high),(17,end),(n,idle))
    return value if t in (0,n) else plant(r,value)

def rim(r,k,t,n):
    airborne=k.endswith('_AIR')
    start=descent(r,0) if airborne else neutral(r)
    def key(center,turn,lean,depth,forward,look,feet=GUARD,toes=(0,0),pitch=0):
        # Grip on opposite sides of one sphere. Carry the ball with the right wrist.
        wrists=[stance.yaw(-s*1.41)@stance.pitch(pitch)@stance.rot((0,1,0),-s*1.3) for s in (1,-1)]
        hands=[V(center)-q@GRIP for q in wrists]
        return body(r,hips=(0,-forward,-depth),yaw_=turn,lean=lean,look=look,
                    hands=hands,wrists=wrists,feet=feet,toes=toes,
                    poles=((.95,.44,-.416),(-.95,.44,-.416)))
    load=key((0,-.592,1.04),-.222,.419,.284,-.03,.124)
    high=key((.019,-.25,2.21),-.118,-.115,.106,-.058,-.446,
             ((.227,-.433,.641),(-.165,.382,.262)) if airborne else GUARD,
             (.272,.723) if airborne else (0,0),-.212)
    arc=key((0,-.87,1.687),.078,.316,.178,.046,.205,
            ((.231,-.455,.503),(-.198,.49,.31)) if airborne else GUARD,
            (.123,.549) if airborne else (0,0))
    hammer=key((0,-.876,.412),.163,1.081,.391,.084,.659,
               ((.264,-.181,.141),(-.238,.354,.216)) if airborne else GUARD,
               (.137,.524) if airborne else (0,0),.44)
    floor=key((.011,-.651,.218),.035,1.394,.534,.091,.87,pitch=.517)
    # Wrist carries the ball almost to the wood, then both arms sweep behind.
    bottom=key((.015,-.708,.277),-.023,1.281,.479,.088,.735,pitch=.33)
    snap=body(r,hips=(-.029,-.036,-.328),yaw_=-.25,lean=.96,look=.426,
              hands=((.625,-.331,.703),(-.659,-.286,.664)))
    flare=body(r,hips=(-.019,-.052,-.203),yaw_=-.419,lean=.548,look=.108,
               hands=((.594,.26,1.101),(-.63,.403,1.242)),bank=-.114)
    recover=body(r,hips=(.033,-.057,-.134),yaw_=-.497,lean=.301,look=-.15,
                 hands=((.572,-.319,1.346),(-.552,-.019,1.183)))
    result=sequence(t,(0,start),(4,load),(9,high),(10,high),(12,arc),(14,hammer),
                    (16,floor),(18,bottom),(22,snap),(27,flare),(32,recover),(n,neutral(r)))
    return result if t in (0,n) else plant(r,result)

def land(r,k,t,n):
    strong=k!='LANDING_LIGHT'
    dunk=k=='LANDING_SPECIAL'
    prepare=body(r,hips=(0,0,-.162),lean=.541,look=.216,hands=((.59,-.534,1.407),(-.602,.09,1.27)))
    plant_l=body(r,hips=(.027,-.025,-(.362 if dunk else .3 if strong else .228)),
                 lean=.817 if dunk else .641 if strong else .44,look=.37 if dunk else .168,
                 hands=((.461,-.577,.627),(-.543,.243,.864)) if dunk else
                       ((.515,-.678,.96),(-.566,-.183,.886)),bank=.182 if dunk else .058)
    lift=body(r,hips=(.019,-.022,-.167),lean=.336,look=-.112,
              hands=((.528,-.466,1.151),(-.591,.017,1.112)))
    if t==n:return neutral(r)
    if dunk:prepare=blend(prepare,plant_l,.32)
    return plant(r,sequence(t,(0,prepare),(4,plant_l),(8,lift),(n,neutral(r))))

def flight(r,k,t,n):
    if k=='FALL_SPECIAL':
        # Spent after the slam. Bent lead leg, empty hand trailing across the body.
        u=(1-cos(t*2*pi/n))*.5
        return body(r,hips=(.016,0,-.113-.051*u),yaw_=.344-.444*u,lean=.768-.23*u,
            look=.52-.34*u,bank=-.199+.14*u,
            hands=((.606,.133+.25*u,1.31+.134*u),(-.155-.496*u,-.787+.31*u,.667+.16*u)),
            feet=((.188,-.388,.526-.246*u),(-.207,.411-.339*u,.219)),toes=(.362,.636))
    if k in ('FALL','FALL_AERIAL'):
        late=k=='FALL_AERIAL'
        spread=body(r,hips=(-.014,.034,-.071),yaw_=-.793,bank=.128,lean=.163,look=.385,
                    hands=((.568,-.714,1.711),(-.702,.43,1.814)),
                    feet=((.223,-.201,.309),(-.181,.372,.401)),toes=(.164,.77))
        feet=body(r,hips=(.024,-.023,-.166),yaw_=-.223,bank=-.119,lean=.54,look=.247,
                  hands=((.696,-.355,1.21),(-.615,.005,1.469)),
                  feet=((.183,-.248,.171),(-.205,.173,.164)),toes=(.172,.271))
        origin=descent(r,0,late)
        return sequence(min(t,n-t),(0,origin),(6,blend(origin,spread if not late else feet,.75)),
                        (n//2,feet if not late else spread))
    second=k.startswith('AIR')
    if t==0:return descent(r,0) if second else stance.posture(r,'CROUCH',1,1)
    # Bring the descent into the jump clip, before the engine requests Fall.
    reach=move(r,k,round(.33*n),n)
    bank=1 if k.endswith('_F') else -1
    opening=body(r,hips=(0,0,-.062),yaw_=-.624,lean=.101,bank=.214*bank,
        look=.211,hands=((.596,-.577,1.77),(-.644,.131,1.981)),
        feet=((.214,-.398,.511),(-.177,.32,.309)),toes=(.302,.76))
    brace=body(r,hips=(0,0,-.138),yaw_=-.172,lean=.461,bank=-.117*bank,
        look=.316,hands=((.615,-.544,1.263),(-.696,.17,1.375)),
        feet=((.252,-.316,.17),(-.218,.269,.192)),toes=(.097,.296))
    return sequence(t,(0,descent(r,0) if second else stance.posture(r,'CROUCH',1,1)),
                    (7,reach),(11,reach),(17,opening),(25,brace),(n,descent(r,0,second)))

def author(rig,profile,bindings):
    basketball(rig,profile)
    def save(k,n,loop,pose,markers=None):
        a=stance.bake(rig,'P9_'+k,timing=(n,loop),pose=lambda r,_,t,d:pose(r,k,t,d))
        for label,t in (markers or {}).items():a.pose_markers.new(label).frame=t
        bindings[k]=dict(action=a.name,loop=loop)
    from .refine import animate
    animate(save)
    for k,(n,marks) in KIT.items():save(k,n,False,jab if k.startswith('JAB') else rim,marks)
    for key,n in [('JUMP_F',35),('JUMP_B',40),('AIR_JUMP_F',50),('AIR_JUMP_B',35),
                  ('FALL',28),('FALL_AERIAL',30),('FALL_SPECIAL',24)]:
        save(key,n,key.startswith('FALL'),flight)
    for key in ['LANDING_LIGHT','LANDING_HEAVY','LANDING_SPECIAL']:
        save(key,12 if key=='LANDING_SPECIAL' else 11,False,land)
    for key in ['PASS_GROUND','PASS_AIR','DUNK_GROUND','DUNK_AIR']:
        n,marks=TIMINGS[key]
        def launch(r,k,t,duration):
            start=descent(r,0) if k.endswith('AIR') else neutral(r)
            finish=flight(r,'FALL_SPECIAL',0,24) if k.startswith('DUNK') else start
            return shot.play(r,k,t,duration,start,finish,grip=GRIP,spacing=.094)
        save(key,n,False,launch,marks)
