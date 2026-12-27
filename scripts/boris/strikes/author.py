"""Bake editable close combat on the supplied Boris rig. Keep the earlier takes."""
import json
import sys
from pathlib import Path
import bpy
from mathutils import Matrix
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from scripts.boris.create_melee_actions import apply,sample,smooth,pose_blend,solve_chain,orient_hand
from scripts.boris.author_kick_proposals import bake
from scripts.humanoid.profile import load_profile

pkg=Path(sys.argv[sys.argv.index('--')+1]).resolve()
profile=load_profile(pkg/'profile.json')
rig=bpy.data.objects['HumanoidRig']
bones=rig.pose.bones
scene=bpy.context.scene
saved=rig.animation_data.action
frame=scene.frame_current
air=sample(rig,bpy.data.actions['BORIS_JUMP'],40)
idle=sample(rig,bpy.data.actions['USER_IDLE'],0)
rig.animation_data.action=None
rest={p.name:p.matrix.copy() for p in bones}
sides={'R':-1,'L':1}


def rotate(name, pitch, yaw):
    bone=bones[name]
    rot=Matrix.Rotation(yaw,4,'Z') @ Matrix.Rotation(pitch,4,'X')
    bone.matrix=Matrix.LocRotScale(bone.head,(rot@rest[name]).to_quaternion(),(1,1,1))
    bpy.context.view_layer.update()


def leg(side, ankle, angle, turn=0):
    solve_chain(rig,'thigh.'+side,'shin.'+side,'foot.'+side,ankle,
                (.12*sides[side],-1,.15))
    rotate('foot.'+side,angle,turn)


def pose(drop=.115, drive=.02, lean=.12, twist=0, R=None, L=None, kick=None,
         balance=0, palm=None, pivot=0, airfeet=None, look=0):
    # Positions use the original scene's meters. Forward is -Y. The trunk
    # leads the wrist, while the head tracks the opponent through the turn.
    apply(rig,idle)
    pelvis=bones['pelvis']
    pelvis.matrix=Matrix.Translation((balance,-drive,-drop))@rest['pelvis']
    bpy.context.view_layer.update()
    rotate('pelvis',lean*.28,twist*.42)
    rotate('spine',lean,twist)
    rotate('head',.055+lean*.22,look+twist*.12)
    for side,sign in sides.items():
        ankle=rest['foot.'+side].translation.copy()
        angle=0
        if airfeet:
            ankle.y,ankle.z,angle=airfeet[side]
        elif kick and side=='R':
            ankle.y,ankle.z,angle=kick
            ankle.x-=.055
        leg(side,ankle,angle,pivot if side=='L' else 0)
    for side,sign in sides.items():
        point=R if side=='R' else L
        if point is None:
            point=(sign*.235,-.35-drive,1.56-drop)
        solve_chain(rig,'upper_arm.'+side,'forearm.'+side,'hand.'+side,point,(sign*.43,.45,-1))
        if side=='R' and palm:
            orient_hand(rig,side,*palm)
        # The original closed hand follows the forearm with a straight wrist.
    return {p.name:p.matrix_basis.copy() for p in bones}


def plant(keys,free=(),stride=None):
    # Re-solve support legs through the interpolated weight transfer.
    # Avoid sliding the standing ankle as the hips travel past it.
    out={}
    for i,j in zip(sorted(keys),sorted(keys)[1:]):
        for t in range(i,j):
            if t==i and not stride:
                out[t]=keys[t]
                continue
            mix=smooth((t-i)/(j-i))
            apply(rig,pose_blend(keys[i],keys[j],mix))
            for side in sides:
                if side in free:continue
                foot=bones['foot.'+side]
                rotation=foot.matrix.to_quaternion()
                anchor=rest[foot.name].translation.copy()
                if stride and side=='L':
                    amount,advance,retreat=stride
                    u=min(1,t/advance if advance else 1,(max(keys)-t)/retreat if retreat else 1)
                    anchor.y-=amount*smooth(u)
                    anchor.z+=.055*4*u*(1-u)
                solve_chain(rig,'thigh.'+side,'shin.'+side,foot.name,anchor,(.12*sides[side],-1,.15))
                foot.matrix=Matrix.LocRotScale(foot.head,rotation,(1,1,1))
                foot.location=(0,0,0)
                bpy.context.view_layer.update()
            out[t]={p.name:p.matrix_basis.copy() for p in bones}
    out[max(keys)]=keys[max(keys)]
    if stride and not stride[2]:
        out[max(keys)]=out[0]
    return out


guard=pose(.11,.015,.15,-.13,R=(-.23,-.33,1.38),L=(.24,-.41,1.44))


def sweep():
    # One knee chambers twice. Keep the left sole down. Show the opponent
    # the toe first, then turn the chest down and drive the heel behind.
    return {0:idle,3:pose(.16,-.03,.14,-.28,kick=(.16,.18,.24),balance=.065),
        5:pose(.255,-.045,-.08,-.13,kick=(-.32,.36,.31),balance=.115,pivot=.12),
        8:pose(.32,.035,-.24,.28,kick=(-.88,.255,-.21),balance=.135,pivot=.28,
               R=(-.36,-.10,1.16),L=(.19,-.40,1.25)),
        11:pose(.34,.065,-.17,.36,kick=(-.94,.175,-.10),balance=.14,pivot=.35,
                R=(-.37,-.055,1.12),L=(.21,-.37,1.20)),
        14:pose(.285,.065,.24,.07,kick=(-.30,.285,.46),balance=.14,pivot=.28),
        16:pose(.245,.025,.53,-.21,kick=(.25,.32,.83),balance=.14,pivot=.19),
        19:pose(.29,-.075,.80,-.37,kick=(.96,.34,1.18),balance=.125,
                R=(-.42,-.55,.82),L=(.28,-.53,1.12),look=-.48),
        22:pose(.30,-.095,.87,-.43,kick=(1.04,.37,1.29),balance=.115,
                R=(-.45,-.64,.81),L=(.29,-.52,1.12),look=-.57),
        26:pose(.25,-.04,.65,-.31,kick=(.59,.31,.85),balance=.115,
                R=(-.39,-.52,.99),look=-.25),
        31:pose(.21,.015,.40,-.13,kick=(.09,.095,.13),balance=.065),
        35:pose(.235,.025,.34,-.06,R=(-.30,-.38,1.03)),
        41:guard,50:idle}


def punch(slot,on,off,duration):
    smash=slot.startswith('FSMASH')
    dash=slot=='DASH_ATTACK'
    left=slot=='JAB2'
    power=smash or dash or slot=='JAB3'
    sign=-1 if left else 1
    def hand(x,y,z):
        return {'L' if left else 'R':(-sign*x,y,z)}
    level={'FSMASH_HIGH':1.67,'FSMASH_LOW':.98,'FSMASH':1.30,
           'JAB1':1.30,'JAB2':1.36,'JAB3':1.22,'DASH_ATTACK':1.17}[slot]
    keys={0:idle,duration:idle}
    if smash:
        keys[5]=pose(.13,-.045,.04,-.21)
    keys[on-(5 if smash else 3 if power else 2)]=pose(
        .235 if power else .12,-.13 if smash else -.025,.18 if power else .10,
        -sign*(.68 if smash else .32),**hand(.38,.12 if power else -.14,1.10 if power else 1.34))
    reach=1.19 if power else .955
    lean=.48 if dash else .34 if power else .21
    drive=.245 if power else .13
    twist=.63 if power else .39
    keys[on]=pose(.17 if power else .12,drive,lean,sign*twist,**hand(.155,-reach,level))
    keys[on+2]=pose(.165 if power else .10,drive+.025,lean+.04,sign*(twist+.11),
                     **hand(.11,-reach-.055,level+.035))
    keys[off+1]=pose(.18 if power else .12,drive*.82,lean*.88,sign*twist*.70,
                     **hand(.17,-reach*.74,level-.055))
    if slot.startswith('JAB'):
        if slot!='JAB1':keys[0]=guard
        keys[off+1]=guard
        if slot=='JAB3':keys[16]=guard
    elif smash:
        keys[32]=pose(.215,.14,.33,.32,R=(-.31,-.39,1.03))
        keys[44]=guard
    else:
        keys[off+(8 if power else 4)]=guard
    return keys


def rising(slot,on,off,duration):
    big=slot=='USMASH'
    return {0:idle,on-4:pose(.34 if big else .24,.06,.42,.40,L=(.31,-.15,.83)),
        on-1:pose(.25,.16,.33,-.14,L=(.18,-.57,1.02)),
        on:pose(.21,.18,.27,-.32,L=(.15,-.68,1.21)),
        on+3:pose(.105,.16,.04,-.56,L=(.12,-.65,1.78)),
        off-2:pose(.048,.105,-.12,-.63,L=(.13,-.34,2.20 if big else 2.06)),
        off+2:pose(.072,.08,-.08,-.48,L=(.19,-.21,2.12 if big else 1.91)),
        off+8:pose(.16,.065,.18,-.18,L=(.24,-.39,1.43)),duration-8:guard,duration:idle}


def boot(slot):
    low=slot=='DTILT'
    z={'FTILT_HIGH':1.43,'FTILT_MIDHIGH':1.26,'FTILT':1.05,
       'FTILT_MIDLOW':.83,'FTILT_LOW':.65,'DTILT':.22}[slot]
    drop=.29 if low else .105
    lean=-.11 if low else -.23
    return {0:idle,3:pose(.14,-.02,.18,-.24,balance=.055,kick=(.13,.13,.11)),
        5 if low else 6:pose(drop,.005,.045,.045,kick=(-.27,.39 if low else .57,.45),balance=.12),
        8 if low else 9:pose(drop,.065,lean,.29,kick=(-.96,z,-.22),balance=.13,pivot=.28,
            R=(-.34,-.19,1.42-drop),L=(.23,-.42,1.51-drop)),
        13:pose(drop+.018,.09,lean-.045,.37,kick=(-1.01,z-.055,-.17),balance=.14,pivot=.34,
            R=(-.34,-.11,1.39-drop),L=(.25,-.39,1.56-drop)),
        18:pose(drop,.045,.045,.11,kick=(-.34,.30 if low else .52,.37),balance=.13,pivot=.15),
        22:pose(.16,.035,.24,-.12,balance=.05),31 if low else 30:idle}


def aerial(slot,duration):
    def fly(tilt,turn,right,left,**kw):
        return pose(.09,.0,tilt,turn,airfeet={'R':right,'L':left},**kw)
    tuck=(.14,.49,.65)
    start=fly(.24,-.23,(-.21,.49,.63),tuck)
    keys={0:air,duration:air}
    if slot=='NAIR':
        keys.update({2:start,5:fly(-.31,.28,(-.99,.99,-.21),tuck,R=(-.47,.13,1.15)),
            9:fly(-.39,.43,(-1.01,1.13,-.27),(.22,.54,.71),R=(-.41,.22,1.1)),
            22:fly(-.28,.30,(-.97,.83,-.11),(.35,.42,.55),R=(-.47,.13,1.08)),
            33:fly(-.12,.18,(-.78,.54,.12),(.21,.39,.41)),39:start})
    elif slot=='FAIR':
        keys.update({4:fly(.08,-.49,(-.29,.46,.55),tuck,R=(-.39,.015,1.52)),
            7:fly(.44,.52,(.33,.28,.64),(-.29,.49,.52),R=(-.18,-.86,1.51)),
            12:fly(.65,.64,(.52,.35,.80),(-.18,.52,.5),R=(-.12,-.91,1.02)),
            17:fly(.62,.58,(.62,.44,.83),tuck,R=(-.11,-.62,.83)),27:start})
    elif slot=='BAIR':
        keys.update({4:start,7:fly(.66,-.41,(1.07,1.02,1.35),(-.27,.52,.34),look=-.61),
            11:fly(.78,-.57,(1.11,1.22,1.56),(-.29,.48,.47),R=(-.41,-.57,.97),look=-.73),
            16:fly(.59,-.34,(.84,.77,1.17),(-.27,.36,.49),look=-.41),23:start})
    elif slot=='UAIR':
        keys.update({2:fly(.27,.26,(-.26,.39,.66),tuck,L=(.3,-.14,1.04)),
            5:fly(.06,-.39,tuck,(-.33,.48,.25),L=(.18,-.62,1.86)),
            9:fly(-.18,-.48,(.17,.29,.42),(-.16,.27,.14),L=(.18,-.26,2.17)),
            14:fly(-.24,-.27,tuck,(-.25,.43,.31),L=(.24,.06,2.05)),22:start})
    else:
        keys.update({4:fly(.42,-.27,(-.32,.75,.29),tuck),
            7:fly(.29,.19,(-.22,.0,.46),(.16,.56,.73),R=(-.39,.19,1.33)),
            12:fly(.18,.25,(-.08,-.06,.63),(.32,.51,.86),R=(-.44,.22,1.41)),
            18:fly(.33,.04,(.08,.09,.70),(.24,.45,.85)),25:start})
    return keys


def slap():
    return {0:idle,5:pose(.16,-.065,.06,-.44,R=(-.60,.06,1.51),palm=((0,.1,1),(.8,-.7,0))),
        8:pose(.20,-.075,.13,-.72,R=(-.77,.15,1.46),palm=((0,.6,.7),(.6,-.7,0))),
        11:pose(.18,.15,.31,.12,R=(-.48,-.71,1.39),palm=((-1,-.5,.25),(.6,-1,0))),
        13:pose(.16,.22,.38,.63,R=(-.055,-.90,1.27),palm=((0,-1,.18),(1,0,0))),
        16:pose(.205,.18,.39,.86,R=(.29,-.60,1.07),palm=((.91,-.41,-.1),(.4,.95,0))),
        21:pose(.20,.12,.35,.77,R=(.20,-.42,.96)),29:guard,39:idle}


def rapid():
    return {0:guard,3:pose(.125,.12,.18,.31,R=(-.19,-.78,1.28)),
        5:pose(.115,.125,.215,.35,R=(-.15,-.82,1.33)),7:guard,
        10:pose(.12,.10,.21,-.34,L=(.16,-.80,1.31)),
        12:pose(.11,.105,.18,-.37,L=(.17,-.83,1.35)),16:guard}


def make(move):
    slot=move['slot']
    duration=move['duration']
    marks=move['markers']
    on,off=marks.get('HIT_1_ON'),marks.get('HIT_1_OFF')
    free=()
    if slot=='DSMASH':
        keys=sweep()
        free=('R',)
    elif slot.startswith('FTILT') or slot=='DTILT':
        keys=boot(slot)
        free=('R',)
    elif slot in ('USMASH','UTILT'):
        keys=rising(slot,on,off,duration)
    elif slot=='SLAP':
        keys=slap()
    elif slot.startswith('RAPID'):
        keys={'RAPID_START':{0:guard,3:pose(.14,.025,.18,-.26),6:guard},'RAPID_END':{0:guard,9:idle},
              'RAPID_LOOP':rapid()}[slot]
    elif slot.endswith('AIR') and not slot.startswith('LANDING'):
        return aerial(slot,duration)
    elif slot.startswith('LANDING') or slot=='MELEE_LANDING':
        keys={0:pose(.17,.07,.32,-.18),3:pose(.26,.065,.41,-.08,R=(-.33,-.38,.97)),
              duration:idle}
        if duration>20:keys[11]=guard
    else:
        keys=punch(slot,on,off,duration)
    strides={'JAB1':(.21,5,7),'JAB2':(.21,0,7),'JAB3':(.21,0,12),
             'RAPID_START':(.21,0,0),'RAPID_LOOP':(.21,0,0),'RAPID_END':(.21,0,8),
             'DASH_ATTACK':(.42,6,14),'UTILT':(.21,6,11),'USMASH':(.26,7,13),'SLAP':(.31,10,13)}
    return plant(keys,free,(.40,14,19) if slot.startswith('FSMASH') else strides.get(slot))


config=json.loads((pkg/'melee.json').read_bytes())
for move in [*config['moves'],config['slap']]:
    if not move['action'].startswith('STRIKE_'):continue
    rig.animation_data.action=None
    keys=make(move)
    assert min(keys)==0 and max(keys)==move['duration'],move
    action=bake(rig,profile,move['action'],keys,move['duration'],move['markers'])
    del action['proposal_only'],action['native_installed']
    print(action.name,len(keys),flush=True)
rig.animation_data.action=None
apply(rig,idle)
rig.animation_data.action=saved
if saved:rig.animation_data.action_slot=saved.slots[0]
scene.frame_set(frame)
bpy.context.preferences.filepaths.save_version=0
assert not (pkg/'boris.blend').exists()
bpy.ops.wm.save_as_mainfile(filepath=str(pkg/'boris.blend'))
