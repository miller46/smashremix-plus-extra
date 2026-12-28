"""Same-camera review of the three smashes and a separate expression reel."""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from source import WORK, write
from review import render


def review(out):
    previous=WORK/'C04'
    moves=[('FSMASH','Belly bump'),('USMASH','Rising headbutt'),('DSMASH','Spinning kicks')]
    acting=[('IDLE','Side-eye',131,198),('RUN_BRAKE','Skid',0,30),('JAB_1','First jab',0,20),
            ('DASH_ATTACK','Dash attack',0,40),('THROW_F','Forward throw',0,36),
            ('DAIR','Down air',0,44),('FALL_SPECIAL','After Up B',0,52),('TAUNT','Taunt',0,60)]
    actors=[]
    for path in (previous,out):
        actor=json.loads((path/'actor.json').read_bytes())
        assert actor['name']==path.name
        actors.append(actor)
    title=ImageFont.truetype('arialbd.ttf',24)
    small=ImageFont.truetype('arialbd.ttf',17)
    gold='#ffdc55'
    snow='#e8f5fd'
    ink='#102233'
    frames=[]
    durations=[]
    samples=[]
    def capture(key,ticks,ids,width,height,ground,scale,angle):
        subset=[dict(a,clips={key:a['clips'][key]}) for a in actors]
        meta=dict(actors=subset,width=width,height=height,ground=ground,scale=scale,studio=True)
        return render(meta,[(i,key,t,angle) for t in ticks for i in ids])
    for key,label in moves:
        n=actors[1]['clips'][key]['n']-1
        assert actors[0]['clips'][key]['n']==n+1
        pics=capture(key,range(n),[0,1],440,197,180,.287,-90)
        for slow in (False,True):
            for t in range(0,n,1 if slow else 2):
                canvas=Image.new('RGB',(440,440),ink)
                d=ImageDraw.Draw(canvas)
                d.text((13,21),label,font=title,anchor='lm',fill=snow)
                d.text((427,22),'1/3 speed' if slow else 'Normal speed',anchor='rm',font=small,fill=gold)
                for i in [0,1]:
                    top=44+199*i
                    canvas.paste(pics[t*2+i],(0,top))
                    d.text((13,top+9),actors[i]['name'],font=small,fill=gold if i else snow)
                if slow and t in (8,12,15,18,21,24,27,31):
                    samples.append(canvas.resize((220,220)))
                frames.append(canvas)
                durations.append(50 if slow else (30,30,40)[(t//2)%3])
            durations[-1]+=350 if slow else 180
    def finish(name):
        path=out/f'{name}.gif'
        frames[0].save(path,save_all=True,append_images=frames[1:],loop=0,duration=durations,disposal=1)
        with Image.open(path) as anim:
            ms=0
            for t in range(anim.n_frames):
                anim.seek(t)
                anim.load()
                ms+=anim.info['duration']
            assert ms==sum(durations)
            print(path.name,ms,path.stat().st_size)
        frames.clear()
        durations.clear()
    finish('smashes')
    plate=Image.new('RGB',(220*8,220*3))
    for i,pic in enumerate(samples):
        plate.paste(pic,((i%8)*220,i//8*220))
    plate.save(out/'smash-review.png')
    faces=[]
    for key,name,start,end in acting:
        pics=capture(key,range(start,end),[1],388,339,303,.469,-57)
        for t,pic in enumerate(pics):
            canvas=Image.new('RGB',(388,388),ink)
            canvas.paste(pic,(0,0))
            d=ImageDraw.Draw(canvas)
            d.text((14,362),name,anchor='lm',fill=snow,font=title)
            d.text((374,362),'1/2 speed',anchor='rm',fill=gold,font=small)
            frames.append(canvas)
            durations.append((30,30,40)[t%3])
            if t in [int(len(pics)*x) for x in (.15,.32,.5,.72)]:
                faces.append(canvas.resize((148,148)))
        durations[-1]+=170
    finish('expressions')
    plate=Image.new('RGB',(148*8,148*4))
    for i,pic in enumerate(faces):
        plate.paste(pic,((i%8)*148,i//8*148))
    plate.save(out/'face-review.png')


def measurements(out):
    previous=WORK/'C04'
    new=np.load(out/'joints.npz')
    current=json.loads((out/'package/animation_sources.json').read_bytes())
    endpoints={}
    for key in ('FSMASH','USMASH','DSMASH'):
        motion=new[key]
        for t in [0,-1]:
            gap=np.linalg.norm(motion[t,:,:,3]-new['IDLE'][0,:,:,3],axis=1).max()
            assert gap<.05,(key,t,gap)
        endpoints[key]=True
    # Select the two ankles after slicing translations to retain time as axis 0.
    feet=new['DSMASH'][12:31,:,:,3][:,[19,24]]
    assert feet.shape==(19,2,3)
    angle=np.unwrap(np.arctan2(feet[:,:,0],feet[:,:,2]),axis=0)
    rotations=(angle[-1]-angle[0])/(np.pi*2)
    radius=np.linalg.norm(feet[:,:,[0,2]],axis=-1)
    assert np.allclose(rotations,2,atol=.005) and radius.min()>360
    assert np.all(np.diff(angle,axis=0)>0)
    assert np.abs(feet.sum(axis=1)[:,[0,2]]).max()<1.
    thrust=new['FSMASH'][15:19,:,:,3]
    assert np.all(thrust[:,2,2]>thrust[:,[6,12],2].max(axis=1)+150)
    head=new['USMASH'][:,8,1,3]
    assert head[14]-head[8]>155
    assert all((previous/'package/animations'/f'{key}.bin').read_bytes()==
               (out/'package/animations'/f'{key}.bin').read_bytes() for key in current if key not in endpoints)
    for f in ('CartmanTaunt.asm','sounds/authority.aifc'):
        assert (previous/'package'/f).read_bytes()==(out/'package'/f).read_bytes()
    def radii(folder):
        return json.loads((folder/'candidate/contacts.json').read_bytes())
    prior,after=radii(previous),radii(out)
    assert set(prior)==set(after)
    for key in after:
        def boxes(data):return data[key][0]['boxes']
        assert {b['damage'] for b in boxes(prior)}=={b['damage'] for b in boxes(after)}
        if key not in endpoints:
            assert len(boxes(prior))==len(boxes(after))
            assert all(a['radius']>b['radius'] for a,b in zip(boxes(after),boxes(prior)))
    write(out/'candidate/smash-motion.json',dict(boot_rotations=rotations.tolist(),
          min_radius=float(radius.min()),max_radius=float(radius.max()),
          head_rise=float(head[14]-head[8]),idle_joins=endpoints,
          increased_non_smash_attacks=len(after)-3,unchanged_clips=len(current)-3,taunt_unchanged=True))


def recovery(out):
    """Place the packed poses at recorded Dream Land offsets from the launch point."""
    baseline=WORK/'C02'
    for name in ('CartmanSky.asm','moves_data.asm','CartmanSpecial.asm','config.yaml'):
        assert (baseline/'package'/name).read_bytes()==(WORK/'C04/package'/name).read_bytes()
    def flight(stage,file,port):
        run=json.loads((stage/'candidate'/file).read_bytes())
        build=json.loads((stage/'candidate/build.json').read_bytes())
        assert run['sha256']==build['sha256']
        poses=[r[port] for r in run['rows']]
        i=next(k for k,r in enumerate(poses) if r['action']=='0xeb')
        return poses[i:i+45]
    traces=[flight(baseline,'battle.json',0),flight(out,'spin.json',2)]
    poses={'0xeb':'USP_GROUND','0x3a':'FALL_SPECIAL','0x3b':'LANDING_SPECIAL'}
    actors=[]
    for stage in (baseline,out):
        a=json.loads((stage/'actor.json').read_bytes())
        actors.append(dict(a,clips={k:a['clips'][k] for k in poses.values()}))
    width=520
    scale=.122
    floor=448
    points=[]
    heights=[]
    for trace in traces:
        assert len(trace)==45
        points.append([(round((p['x']-trace[0]['x'])*scale)+44,
                        floor-round((p['y']-trace[0]['y'])*scale)) for p in trace])
        heights.append(round(max(p['y'] for p in trace)-trace[0]['y']))
    shots=render(dict(actors=actors,width=118,height=130,ground=86,scale=scale,studio=False),
                 [(i,poses[p['action']],int(p['t']),-83) for i,rows in enumerate(traces) for p in rows])
    bold=ImageFont.truetype('arialbd.ttf',23)
    small=ImageFont.truetype('arialbd.ttf',17)
    frames=[]
    durations=[]
    for t in range(45):
        frame=Image.new('RGB',(width,width),'#122737')
        d=ImageDraw.Draw(frame)
        d.text((17,15),'UP B   /   GAS BLAST',font=bold,fill='#ffce41')
        d.text((502,19),'1/3 speed',font=small,anchor='ra',fill='white')
        for i,name in enumerate(('C02     Previous',f'{out.name}     New')):
            x0=i*260
            color=('#b7d5dd','#ffce41')[i]
            d.rectangle((x0+3,58,x0+256,floor),fill='#426078')
            d.text((x0+16,70),name,font=small,fill='white')
            for y in range(0,2501,500):
                h=floor-round(scale*y)
                d.line((x0+4,h,x0+255,h),fill='#56778b')
            line=[(x0+x,y) for x,y in points[i][:t+1]]
            if len(line)>1:d.line(line,fill=color,width=3)
            x,y=line[-1]
            pic=shots[45*i+t]
            data=np.array(pic).astype(int)
            mask=(data[:,:,2]-data[:,:,0]!=22)|(data[:,:,1]-data[:,:,0]!=9)
            frame.paste(pic,(x-59,y-86),Image.fromarray(mask.astype('uint8')*255))
            d.text((x0+130,469),f'Peak   {heights[i]:,}',anchor='ma',font=bold,fill=color)
        frames.append(frame)
        durations.append(50)
    durations[0]+=320
    durations[-1]+=980
    frames[0].save(out/'recovery.gif',save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=1)
    frames[-1].save(out/'recovery.png')
    print('Dream Land peaks',heights)


if __name__=='__main__':
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    stage=WORK/sys.argv[1]
    review(stage)
    measurements(stage)
    recovery(stage)
