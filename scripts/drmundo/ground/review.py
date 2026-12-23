"""Decode the packed clips on the original fitted surfaces, including the dash carrier."""
from casebook import *
from scripts.blitz_humanoid.animation import decode_tracks,unpack_pose
from scripts.drmundo.native_recovery import local
import numpy as np, subprocess
from PIL import Image,ImageDraw
d=dest()
actor=read(LAST/'M05/actor.json')
motion=actor['motion']
actor['motion']={k:v for k,v in motion.items() if k[3:] in ('RUN','DASH','IDLE','CROUCH_IDLE','CROUCH_END','WALK_MEDIUM','FALL')}
assert digest(SRC/'character.bin')==digest(PKG/'character.bin')
profile=read(SRC/'profile.json')
verts=np.array(actor['v'])
def cloud(i):
    v=verts[verts[:,0]==i,1:]
    return np.c_[v,np.ones(len(v))]
skin={j:cloud(j) for j in range(25) if (verts[:,0]==j).any()}
blade=verts[sorted(set(i for f in actor['tris'] if f[-1] for i in f[:3])),1:]
edge=np.c_[blade,np.ones(len(blade))]
def collect(pkg,prefix):
    m=read(pkg/'source-manifest.json')
    for slot in SLOTS:
        label=slot
        if slot not in m['animations']:slot=alias(slot)
        clip=(pkg/'animations'/(slot+'.bin')).read_bytes()
        if slot=='DASH_ATTACK':
            tracks,_=split_body(clip,bytes.fromhex(m['dash_body_animation_hex']),m['dash_authoring']['native_reference'])
        else:tracks=decode_tracks(clip,26)
        markers=marks(m,slot)
        assert all(r.duration==markers['END'] and not r.loop for r in tracks.values())
        poses=[]
        for t in range(markers['END']+1):
            world=[]
            for j in profile['joints']:
                a=np.asarray(local(unpack_pose(tracks[j['index']].sample(t))))
                world.append(a if j['parent']==None else world[j['parent']]@a)
            poses.append((np.asarray(world)[:,:3]*1.05).round(5))
        actor['motion'][prefix+label]=np.array(poses).tolist()
        actor.setdefault('marks',{})[label]=markers

collect(SRC,'old')
collect(PKG,'new')
def join(a,b):return max(float(np.linalg.norm(v@(a[i]-b[i]).T,axis=1).max()) for i,v in skin.items())
def measure():
    stats={}
    def base(slot,t):return np.array(actor['motion']['new'+slot][t])
    for slot in SLOTS:
        pose=np.asarray(actor['motion']['new'+slot])
        marker=actor['marks'][slot]
        t=marker['HIT_ON']
        def points(i,v):return v@pose[:,i].transpose(0,2,1)
        sw=points(12,edge)
        lh=points(6,skin[6])
        soles=np.stack([points(i,skin[i])[:,:,1].min(axis=1) for i in (19,24)])
        r=pose[:,:,:,:3]/1.05
        angle=np.rad2deg(np.arccos(np.clip(((r[1:]*r[:-1]).sum(axis=(2,3))-1)/2,-1,1)))
        pos=np.linalg.norm(np.diff(pose[:,:,:,3],axis=0),axis=2)
        j=int(sw[:,:,1].min(axis=1).argmin())
        first=base('RUN',0) if slot=='DASH_ATTACK' else base('JAB_1',14) if slot=='JAB_2' else base('CROUCH_IDLE',0) if slot=='DTILT' else base('IDLE',0)
        lead=lh if slot=='JAB_1' else sw
        reach=lead[t:marker['HIT_OFF'],:,2]
        v=lead[t:marker['HIT_OFF'],:,1]
        rear=lh[32:37,:,2].min() if slot=='DSMASH' else None
        stats[slot]=dict(start_gap=join(pose[0],first),end_gap=join(pose[-1],base('CROUCH_IDLE',0) if slot=='DTILT' else base('IDLE',0)),
            blade_floor=sw[:,:,1].min(),low_tick=j,hand_floor=lh[:,:,1].min(),sole_floor=soles.min(),
            floating=soles.min(axis=0).max(),peak_deg=angle.max(),peak_change=np.unravel_index(int(angle.argmax()),angle.shape)[0].item(),
            peak_step=pos.max(),forward=reach.max(),low=v.min(),high=v.max(),back=rear)
        s=stats[slot]
        print('%-12s'%slot,'blade%4d@%2d hand%4d boot%3d float%3d turn%3d@%2d step%3d hit%4d y%4d..%4d'%(
            s['blade_floor'],j,s['hand_floor'],s['sole_floor'],s['floating'],s['peak_deg'],s['peak_change'],s['peak_step'],s['forward'],s['low'],s['high']),flush=True)
    save(d/'geometry.json',stats)
measure()
payload=json.dumps(actor,separators=(',',':'))
(d/'actor.json').write_text(payload)
def sheet(name,rows,angle=-82,scale=.105,base=False):
    w,h=193,164
    im=Image.new('RGB',(7*w,len(rows)*h),'#242232')
    pen=ImageDraw.Draw(im)
    views=[dict(slot=slot,t=t,W=w,H=h,angle=angle,base=base,scale=scale,center=(120 if angle<0 else -120) if abs(angle)>40 else 0,ground=h-12)
        for slot in rows for t in times[slot]]
    raw=subprocess.run(['node','--v8-pool-size=1',str(HERE.parent/'specials/draw.js')],input=('['+payload+','+json.dumps(views)+']').encode(),stdout=subprocess.PIPE,check=True).stdout
    step=w*h*4
    assert len(raw)==step*len(views)
    for i,v in enumerate(views):
        x=i%7*w;y=i//7*h
        shot=Image.frombytes('RGBA',(w,h),raw[i*step:(i+1)*step])
        pen.line((x,y+h-12,x+w,y+h-12),fill='#514b62')
        im.paste(shot,(x,y),shot)
        pen.text((x+3,y+3),v['slot']+'  '+str(v['t']),fill='#c5ff8f')
    im.save(d/(name+'.png'))
times=dict(JAB_1=[0,3,6,8,11,14,19],JAB_2=[0,6,10,13,16,21,28],DASH_ATTACK=[0,5,9,13,16,21,29],
    DTILT=[0,5,9,12,16,21,28],UTILT=[0,6,11,14,16,22,28],USMASH=[0,8,11,13,18,25,35],
    DSMASH=[5,10,15,19,26,32,39])
for s in SLOTS:
    if s.startswith('FTILT'):times[s]=[0,5,10,13,16,21,27]
    if s.startswith('FSMASH'):times[s]=[0,11,14,17,21,28,37]
slots=list(SLOTS)
sheet('rounds',slots[:3],scale=.119)
sheet('tilts',slots[3:10],scale=.116)
sheet('smash',slots[10:])
if 'all' in sys.argv:
    sheet('reverse',slots,80)
    sheet('front',slots,-9)
    sheet('previous',slots,base=True)
