"""Fitted mesh, decoded full-rate motion and flight-to-floor diagnostics."""
from ward import *
from scripts.blitz_humanoid.animation import decode_tracks,unpack_pose
from scripts.drmundo.native_recovery import local
import numpy as np, subprocess
from PIL import Image,ImageDraw
d=dest()
actor=read(LAST/'M06/actor.json')
actor['motion']={}
actor['marks']={}
baseline='baseline' in sys.argv
if not baseline:assert digest(SRC/'character.bin')==digest(PKG/'character.bin')
profile=read(SRC/'profile.json')
verts=np.array(actor['v'])
def cloud(i):
    v=verts[verts[:,0]==i,1:]
    return np.c_[v,np.ones(len(v))]
skin={j:cloud(j) for j in range(25) if (verts[:,0]==j).any()}
blade=verts[sorted(set(i for f in actor['tris'] if f[-1] for i in f[:3])),1:]
edge=np.c_[blade,np.ones(len(blade))]
def collect(pkg,prefix):
    meta=read(pkg/'source-manifest.json')
    for slot in (*SLOTS,'JUMP_F','AIR_JUMP_F','FALL','FALL_AERIAL','IDLE','LANDING_LIGHT','LANDING_HEAVY'):
        clip=(pkg/'animations'/(slot+'.bin')).read_bytes()
        tracks=decode_tracks(clip,26)
        rate=2 if slot=='LANDING_HEAVY' else 1
        duration=tracks[0].duration
        if slot in SLOTS:
            mk=dict(meta['animations'][slot]['markers'])
            assert all(r.duration==mk['END'] and not r.loop for r in tracks.values())
            actor['marks'][slot]=mk
        poses=[]
        for frame in range(rate*duration+1):
            world=[]
            for j in profile['joints']:
                a=np.asarray(local(unpack_pose(tracks[j['index']].sample(frame/rate))))
                world.append(a if j['parent']==None else world[j['parent']]@a)
            poses.append((np.asarray(world)[:,:3]*1.05).round(5))
        actor['motion'][prefix+slot]=np.array(poses).tolist()
collect(SRC,'old')
collect(SRC if baseline else PKG,'new')

def gap(a,b):
    return max(float(np.linalg.norm(v@(a[i]-b[i]).T,axis=1).max()) for i,v in skin.items())
def measure(prefix):
    pose={s[3:]:np.array(v) for s,v in actor['motion'].items() if s.startswith(prefix)}
    stats={}
    for slot in SLOTS:
        a=pose[slot]
        def points(i,v):return v@a[:,i].transpose(0,2,1)
        sw=points(12,edge)
        lh=points(6,skin[6])
        soles=np.stack([points(i,skin[i])[:,:,1].min(axis=1) for i in (19,24)])
        r=a[:,:,:,:3]/1.05
        angle=np.rad2deg(np.arccos(np.clip(((r[1:]*r[:-1]).sum(axis=(2,3))-1)/2,-1,1)))
        ix=np.unravel_index(angle.argmax(),angle.shape)
        s=dict(blade_floor=sw[:,:,1].min(),low_tick=int(sw[:,:,1].min(axis=1).argmin()),
            hand_floor=lh[:,:,1].min(),boot_min=soles.min(),float_max=soles.min(axis=0).max(),
            peak_deg=angle.max(),peak_tick=int(ix[0]),peak_part=int(ix[1]),
            peak_step=np.linalg.norm(np.diff(a[:,:,:,3],axis=0),axis=2).max())
        if slot in AERIALS:
            start,end=COMBAT[slot]['windows'][0]
            paths=(lh if slot=='BAIR' else sw)[start:end]
            j=6 if slot=='BAIR' else 12
            centers=a[start:end,j]@np.array(([70,-16,-11] if j==6 else [-2,-148,-56])+[1])
            s.update(entry=gap(a[0],pose['FALL'][0]),exit=gap(a[-1],pose['FALL'][0]),
                forward=paths[:,:,2].max(),rear=paths[:,:,2].min(),low=paths[:,:,1].min(),high=paths[:,:,1].max(),
                centers=centers.round(2).tolist(),travel=np.linalg.norm(np.diff(centers,axis=0),axis=1).sum())
        else:
            attack=slot[8:]
            s.update(exit=gap(a[-1],pose['IDLE'][0]),other_boot=soles.max(),
                impact_gaps=[gap(p,a[0]) for p in pose[attack]])
        stats[slot]=s
        if prefix=='new':
            info=('reach %.0f..%.0f Y%.0f..%.0f travel%.0f'%(s['rear'],s['forward'],s['low'],s['high'],s['travel'])) if slot in AERIALS else 'other %.1f'%s['other_boot']
            print('%-12s'%slot,'edge%4d@%2d palm%4d boot%4d float%3d rot%2d@%2d:%d exit%.1f'%(
                s['blade_floor'],s['low_tick'],s['hand_floor'],s['boot_min'],s['float_max'],s['peak_deg'],s['peak_tick'],s['peak_part'],s['exit']),info)
    return stats

save(d/'geometry.json',{k:measure(k) for k in ['old','new']})
payload=json.dumps(actor,separators=(',',':'))
(d/'actor.json').write_text(payload)
def sheet(name,rows,angle=-82,scale=.105,base=False):
    w,h=182,192
    im=Image.new('RGB',(7*w,len(rows)*h),'#242232')
    pen=ImageDraw.Draw(im)
    views=[dict(slot=slot,t=t,W=w,H=h,angle=angle,base=base,scale=scale,center=0,ground=176 if slot in LANDINGS else 142)
        for slot in rows for t in times[slot]]
    raw=subprocess.run(['node','--v8-pool-size=1',str(HERE.parent/'specials/draw.js')],input=('['+payload+','+json.dumps(views)+']').encode(),stdout=subprocess.PIPE,check=True).stdout
    step=w*h*4
    assert len(raw)==step*len(views)
    for i,v in enumerate(views):
        x=i%7*w;y=i//7*h
        shot=Image.frombytes('RGBA',(w,h),raw[i*step:(i+1)*step])
        if v['slot'] in LANDINGS:pen.line((x,y+176,x+w,y+176),fill='#595374')
        im.paste(shot,(x,y),shot)
        pen.text((x+3,y+3),v['slot']+'  '+str(v['t']),fill='#c5ff8f')
    im.save(d/(name+'.png'))
times=dict(NAIR=[0,4,7,10,13,20,32],FAIR=[0,7,11,13,16,24,34],BAIR=[0,6,10,12,15,22,32],
    UAIR=[0,4,7,9,12,20,28],DAIR=[0,8,13,15,18,24,35])
for slot in LANDINGS:
    n=COMBAT[slot]['duration']
    times[slot]=[0,2,4,round(n*.44),round(n*.65),n-2,n]
sheet('air',AERIALS,scale=.102)
sheet('plant',LANDINGS,scale=.122)
if 'all' in sys.argv:
    sheet('reverse',SLOTS,82,.105)
    sheet('front',SLOTS,-6,.104)
