"""Fitted mesh, decoded full-rate motion and palm and partner diagnostics."""
from clinic import *
from scripts.blitz_humanoid.animation import decode_tracks,unpack_pose
from scripts.drmundo.native_recovery import local
import numpy as np, subprocess
from PIL import Image,ImageDraw
d=dest()
actor=read(LAST/'M07b/actor.json')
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
    for slot in (*SLOTS,'IDLE','GRAB_HOLD'):
        if slot=='GRAB_HOLD':
            if 'grapple' not in meta:
                actor['motion'][prefix+slot]=[actor['motion'][prefix+'GRAB_PULL'][-1]]*61
                continue
            clip=bytes.fromhex(meta['grapple']['hold']['data'])
        else:clip=(pkg/'animations'/(slot+'.bin')).read_bytes()
        tracks=decode_tracks(clip,26)
        rate=1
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
times=dict(GRAB=[0,4,8,10,13,18,23],GRAB_PULL=[0,3,6,9,12,15,18],GRAB_HOLD=[0,8,14,23,34,46,55],
    THROW_F=[0,6,12,16,20,26,34],THROW_B=[0,7,12,17,22,26,36])

def measure(prefix):
    pose={s[3:]:np.array(v) for s,v in actor['motion'].items() if s.startswith(prefix)}
    stats={}
    for slot,where in times.items():
        a=pose[slot]
        def points(i,v):return v@a[:,i].transpose(0,2,1)
        sw=points(12,edge)
        lh=points(6,skin[6])
        soles=np.stack([points(i,skin[i])[:,:,1].min(axis=1) for i in (19,24)])
        r=a[:,:,:,:3]/1.05
        angle=np.rad2deg(np.arccos(np.clip(((r[1:]*r[:-1]).sum(axis=(2,3))-1)/2,-1,1)))
        ix=np.unravel_index(angle.argmax(),angle.shape)
        palm=a[:,6]@np.array([*PALM_LOCAL_NATIVE,1])
        s=dict(blade_floor=sw[:,:,1].min(),low_tick=int(sw[:,:,1].min(axis=1).argmin()),
            hand_floor=lh[:,:,1].min(),boot_min=soles.min(),float_max=soles.max(),
            peak_deg=angle.max(),peak_tick=int(ix[0]),peak_part=int(ix[1]),palm=palm.round(3).tolist(),
            max_step=np.linalg.norm(np.diff(palm,axis=0),axis=1).max(),
            entry=gap(a[0],pose[{'GRAB':'IDLE','GRAB_PULL':'GRAB'}.get(slot,'GRAB_PULL')][{'GRAB':0,'GRAB_PULL':11}.get(slot,-1)]),
            exit=gap(a[-1],pose['GRAB_HOLD' if slot in ('GRAB_PULL','GRAB_HOLD') else 'IDLE'][0]))
        stats[slot]=s
        if prefix=='new':
            print('%s floor%.1f@%d toe%.1f ang%d@%d:%d joins%.1f/%.1f step%.1f'%(slot,s['blade_floor'],s['low_tick'],s['float_max'],s['peak_deg'],s['peak_tick'],s['peak_part'],s['entry'],s['exit'],s['max_step']))
            print(' '.join('%d:%d/%d/%d'%(i,*palm[i]) for i in where))
    return stats
g={k:measure(k) for k in ['old','new']}
save(d/'geometry.json',g)
payload=json.dumps(actor,separators=(',',':'))
(d/'actor.json').write_text(payload)
def sheet(name,angle):
    w,h=188,164
    im=Image.new('RGB',(7*w,len(times)*h),'#242232')
    pen=ImageDraw.Draw(im)
    views=[dict(slot=s,t=t,W=w,H=h,angle=angle,scale=.114,center=0,ground=154)
        for s,row in times.items() for t in row]
    raw=subprocess.run(['node','--v8-pool-size=1',str(HERE.parent/'specials/draw.js')],input=('['+payload+','+json.dumps(views)+']').encode(),stdout=subprocess.PIPE,check=True).stdout
    step=w*h*4
    assert len(raw)==step*len(views)
    for i,v in enumerate(views):
        x=i%7*w;y=i//7*h
        shot=Image.frombytes('RGBA',(w,h),raw[i*step:(i+1)*step])
        pen.line((x,y+154,x+w,y+154),fill='#595374')
        im.paste(shot,(x,y),shot)
        pen.text((x+3,y+3),v['slot']+'  '+str(v['t']),fill='#c5ff8f')
    im.save(d/(name+'.png'))
sheet('poses',-83)
if 'all' in sys.argv:sheet('front',0);sheet('reverse',83)
