"""Inspect projected boot breakthrough and play two packed actors at matching speed."""
from compare import *

def projection(actor,slots,angle=-90):
    stats={}
    for s in slots:
        frames=[(0,s,i,angle) for i in range(actor['clips'][s]['n'])]
        images=raster([actor],frames,190,.223,.82)
        # Only count shoe red above a band of robe blue in the lower silhouette.
        counts=[]
        for image in images:
            r,g,b=np.asarray(image)[106:158].astype('i').transpose(2,0,1)
            boot=(r>74)&(r>2*g)&(r>2*b)
            cloth=(b>96)&(b>2*r)&(g>45)
            occlusion=np.cumsum(cloth[::-1],axis=0)[::-1]
            counts.append(int(np.count_nonzero(boot&(occlusion>=2))))
        stats[s]=dict(frames=len(frames),flagged=sum(v>0 for v in counts),peak=max(counts),frame=counts.index(max(counts)))
    return stats

def reel(folder):
    code=(folder/'index.html').read_text(encoding='utf8')
    new,old=json.loads(code.split('const cfg=',1)[1].split(', draw=study(cfg)',1)[0])['actors']
    slots=['IDLE','WALK_SLOW','WALK_MEDIUM','WALK_FAST','DASH','RUN','RUN_BRAKE','RUN_TURN','TURN']
    checks={k:projection(a,slots) for k,a in [('K6',old),(folder.name,new)]}
    write(folder/'hem.json',checks)
    print('Shoe check',[(k,sum(r['frames'] for r in v.values()),sum(r['flagged'] for r in v.values())) for k,v in checks.items()])
    extra=['CROUCH','CROUCH_IDLE','CROUCH_END','JUMP_SQUAT','LANDING_HEAVY','LANDING_LIGHT','LANDING_SPECIAL']
    angles={'side':{**checks[folder.name],**projection(new,extra)}}
    for key,d in [('front',0),('reverse',90)]:
        angles[key]=projection(new,slots+extra,d)
    write(folder/'angles.json',angles)
    print('Three views',[(k,s,r['peak']) for k,v in angles.items() for s,r in v.items() if r['flagged']])
    frames=[]
    for s,label,reps,view in [('IDLE','Idle',1,-30),('WALK_FAST','Quick steps',1,-90),('RUN','Run',3,-90),
          ('USP_AIR','Up B',1,-90),('FALL_SPECIAL','After Up B',1,-90),('LANDING_SPECIAL','Landing',1,-90),
          ('HEX_GROUND','Down B',2,-90),('TAUNT','Taunt',1,-90)]:
        moments=[(i,s,t,view) for t in range(0,new['clips'][s]['n']-1,2) for i in range(2)]
        rendered=raster([old,new],moments,290,.229,.71)
        for _ in range(reps):
            for k in range(0,len(rendered),2):
                pair=Image.new('RGB',(582,290),'#415269')
                pair.paste(rendered[k],(0,0));pair.paste(rendered[k+1],(292,0))
                d=ImageDraw.Draw(pair)
                d.text((14,12),'K6    '+label,fill='#cedeec')
                d.text((305,12),folder.name+'    '+label,fill='#83ecff')
                frames.append(pair)
    delay=[30,30,40]*(len(frames)//3+1)
    frames[0].save(folder/'motion.gif',save_all=True,append_images=frames[1:],duration=delay[:len(frames)],loop=0,optimize=False)
    print('Nominal-speed side-by-side study',len(frames),'frames')
if __name__=='__main__':
    lease();reel(OUT/sys.argv[1])
