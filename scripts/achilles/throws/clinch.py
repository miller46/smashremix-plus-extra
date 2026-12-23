"""A06. Both hands stay on their weapons. Native 29 follows the shield face."""
import sys,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'ground'))
import stage
from motion import *
from scripts.blitz_humanoid.animation import encode_track,decode_tracks,pack_pose,unpack_pose,serialize_tracks
from scripts.achilles.native_audit import local

META={
    'GRAB':(20,False,dict(SEARCH_ON=4,SEARCH_OFF=8,END=20)),
    'GRAB_PULL':(8,False,dict(LOCK=6,END=8)),
    'GRAB_WAIT':(12,True,dict(HOLD=0,END=12)),
    'THROW_F':(24,False,dict(LOAD=4,RELEASE=9,END=24)),
    'THROW_B':(29,False,dict(LOAD=4,RELEASE=12,END=29))}
ROUTES={s:0xa6+i for i,s in enumerate(META)}
# Attack ID, damage, angle, growth, set knockback, base knockback, element.
HITS={'THROW_F':(0x34,11,30,83,0,52,0),'THROW_B':(0x34,14,54,98,0,53,0)}
LEAD=(66,199,0,.0,.12)
TRAIL=(-67,-129,0,.24,-.48)
# Reach out along the far side, then close the near side with the spear.
REACH=stance((244,75,4,-.38,.69,-.76,-.04,.23),LEAD,TRAIL,
    (66,-33,206,-.025,-1.17),(-101,60,57,-.49,.026))
CLAMP=stance((225,44,-6,-.25,.56,-.43,.055,.195),LEAD,R,
    (55,-30,157,.025,-1.30),(-33,-12,150,-.03,.069))
HOLD=stance((245,12,-8,-.33,.51,-.45,.075,.22),LEAD,R,
    (57,-36,160,-.034,-1.305),(-29,-74,124,.087,.04))
REEL=stance((274,-11,-7,-.12,.35,-.16,.048,.125),L,R,
    (33,-78,144,.09,-.45),(-55,113,78,-.195,-.125))

def target(slot,t):
    if slot=='GRAB':
        gather=stance((247,13,-5,-.28,.51,-.61,-.03,.24),(70,164,32,.26,.09),R,
            (87,-66,148,-.03,-.28),(-85,74,-26,-.58,-.015))
        return sequence(t,(0,HOME),(2,gather),(4,REACH),(7,REACH),(10,CLAMP),
                        (14,REEL),(17,.6*CHECK+.4*HOME),(20,HOME))
    if slot=='GRAB_PULL':
        return sequence(t,(0,REACH),(3,CLAMP),(6,.2*CLAMP+.8*HOLD),(8,HOLD))
    if slot=='GRAB_WAIT':return HOLD.copy()
    if slot=='THROW_F':
        # Collapse under the trapped fighter. Lift the shaft clear of the
        # shield, punch straight through and let the rear heel come up.
        load=stance((198,-28,6,-.32,.65,-.72,-.04,.18),LEAD,R,
            (61,-8,121,-.09,-1.08),(-63,-25,161,.01,.032))
        heave=stance((254,19,3,-.35,.59,-.87,-.055,.09),LEAD,TRAIL,
            (40,-12,156,-.3,-.67),(-82,123,27,-.48,-.035))
        fire=stance((277,94,3,-.55,.57,-1.04,-.12,.055),LEAD,(-71,-129,0,.51,-.34),
            (-25,-4,220,-.32,-.028),(-94,128,-109,-.31,-.023))
        drive=stance((262,126,5,-.59,.76,-.94,-.081,.15),LEAD,(-67,-110,37,.71,-.28),
            (-37,-11,218,-.24,.026),(-108,82,-147,-.13,-.017))
        recover=stance((244,49,8,-.45,.63,-.79,-.067,.23),LEAD,TRAIL,
            (6,-79,158,-.01,.39),(-98,13,-98,-.18,-.035))
        step=stance((291,2,1,-.26,.39,-.44,.0,.12),(69,169,23,.1,.12),R,
            (4,-54,161,-.19,.58),(-81,-24,11,-.165,.018))
        return sequence(t,(0,HOLD),(4,load),(6,heave),(9,fire),(11,drive),
                        (16,recover),(20,step),(24,HOME))
    assert slot=='THROW_B'
    # Lever under the hips. Plant the shaft by the back heel, uncoil and
    # roll the disc over the crest. Keep the point clear during the rebound.
    under=stance((175,51,5,-.28,.77,-.51,.16,.32),LEAD,R,
        (34,-67,134,-.61,-1.12),(-18,-66,107,-.22,.03))
    scoop=stance((228,43,2,-.37,.36,-.63,.22,-.12),LEAD,R,
        (6,-1,192,-1.045,-.87),(-43,-78,90,-1.16,.035))
    lift=stance((319,6,-4,-.21,-.19,-.41,.20,-.64),(68,157,0,.21,.115),(-62,-123,0,.18,-.46),
        (-52,123,155,-1.39,-.73),(-53,-129,-36,-1.76,-.016))
    above=stance((310,-26,-5,-.06,-.45,-.11,.20,-.94),(68,149,0,.03,.10),R,
        (-58,179,-24,-1.77,-.10),(-46,-116,-51,-2.12,-.021))
    snap=stance((315,-47,-3,.19,-.46,.24,.19,-.92),(68,108,31,-.21,.14),R,
        (-66,200,-67,-1.89,.017),(-50,-130,-42,-2.32,-.02))
    cast=stance((268,-78,-2,.24,-.54,.44,.14,-.86),(67,143,0,-.16,.19),R,
        (-67,144,-146,-2.32,.055),(-57,-130,-21,-2.47,-.02))
    finish=stance((212,-69,3,.37,-.24,.95,.08,-.44),(74,135,0,-.22,.095),R,
        (-48,57,-196,-2.91,.15),(-72,-95,-30,-2.79,-.03))
    fold=stance((243,-31,-5,.16,.25,.34,.16,.02),L,R,
        (-10,109,-102,-1.87,-.04),(-95,-32,-79,-1.94,-.041))
    rise=stance((274,12,10,-.16,.43,-.49,.08,.195),L,R,
        (13,31,148,-.72,.12),(-133,-52,-14,-.88,-.015))
    return sequence(t,(0,HOLD),(4,under),(7,scoop),(9,lift),(11,above),(12,snap),(14,cast),
                    (16,finish),(20,fold),(24,rise),(29,HOME))

def act(slot,t):
    p=target(slot,t)
    m=build(slot,t,p)
    if slot=='THROW_B':
        gaze=1.79*smooth((t-8)/6)*smooth((24-t)/7)
        for j in (7,8):m[j,:,:3]=ry(gaze)@m[j,:,:3]
        m[8,:,3]=m[7,:,3]+m[7,:,:3]@(REST[8]-REST[7])
    return m

def attachment(slot,t,hand):
    # Hand local +X points down, -Y is the outward normal. 64 units to
    # the emblem and 81 more to the opponent's centre. The opponent pivots
    # independently of the wrist and the immutable body root.
    p=hand@v(9,-145,0,1)
    tilt=0.
    if slot=='THROW_B':
        tilt=sequence(t,(0,v(0)),(4,v(.28)),(7,v(-.19)),(10,v(-1.42)),
                      (12,v(-2.37)),(18,v(-3.1)))[0]
    elif slot=='THROW_F':
        tilt=.31*smooth((t-4)/5)
    # Native Pull faces the captor. Keep that heading when the throw
    # takes over, and roll around the stage axis rather than the wrist.
    if slot in HITS:
        p[1]-=46*(1-smooth(t/4))
    return [-tilt,pi,0,*p[:3],1,1,1]

def attach(slot,raw,profile):
    """Compile the joint-29 track from the saved shield, as in ring_anchor."""
    joint=profile['joints'][25]
    assert joint['engine_id']==29 and joint['parent']==0
    tracks=decode_tracks(raw,26)
    n,loop,_=META[slot]
    assert all(track.duration==n and track.loop==loop for track in tracks.values())
    poses=[]
    for t in range(n+1):
        hand=np.eye(4)
        j=6
        while j:
            hand=np.array(local(unpack_pose(tracks[j].sample(t))))@hand
            j=profile['joints'][j]['parent']
        poses.append(pack_pose(attachment(slot,t,hand)))
    offsets=[(i&65535)*4 for i in struct.unpack_from('>26I',raw)]
    parts={j:raw[offsets[j]:offsets[j+1]] for j in range(25)}
    parts[25]=encode_track(poses,loop=loop)
    return serialize_tracks(parts,26)

if __name__=='__main__':
    limb=np.array(((0,0,1),(-1,0,0),(0,-1,0)))
    for s,(n,_,marks) in META.items():
        for t in range(n+1):
            m=act(s,t)
            vertices=m[coords[:,0].astype(int)]
            bot=np.einsum('ni,ni->n',vertices[:,1,:3],coords[:,1:])+vertices[:,1,3]
            h=m[6].copy()
            h[:,:3]=h[:,:3]@limb
            if bot.min()<-.1 or t in marks.values() or s.startswith('THROW') and t<marks['RELEASE']:
                print(s,t,'floor',round(bot.min()),'hold',np.round(attachment(s,t,h)[3:6]),
                      'spear',m[12,:,3].round())
