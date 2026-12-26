"""Z09a playtest comparison using the real packed motion and fitted mesh."""
from review import *

POSES={'FAIR':[4,7,9,14,20,25],
       'NAIR':[3,6,10,14,20,25],
       'LANDING_NAIR':[0,2,4,6,8,11],
       'DSMASH':[12,18,20,22,25,33],
       'SPD_START':[3,6,9,13,17,23],
       'SPD_AIR_WHIFF':[3,6,9,13,17,23]}
def poses(v):
    out=D/v
    body=actor(out/'Zangief',POSES)
    for tag,angle in [('side',-90),('deep',-48)]:
        images=[]
        for k,ts in POSES.items():
            shots=[(0,k,t,angle) for t in ts]
            batch=render([body],shots,213,208,.212)
            for p,t in zip(batch,ts):
                ImageDraw.Draw(p).text((6,6),k+' '+str(t),fill='#9dcdda',font=ImageFont.truetype('arialbd.ttf',12))
            images.extend(batch)
        board(out/(tag+'.png'),images,6)
MOVES=[
    ('FAIR','Dropkick','FORWARD AIR',.615,'Watch the heels meet as he turns sideways. The two boots drive out on the same line.'),
    ('NAIR','Clothesline','NEUTRAL AIR',.595,'He pulls his arms in, then opens his chest and strikes with both forearms.'),
    ('DSMASH','Low sweep','DOWN SMASH',.60,'Follow the turn between the first low kick and the second heel strike on ticks 24–27.'),
    ('SPD_START','Missed grab','NEUTRAL B',.63,'He reaches high and low, closes both palms and hauls up empty hands. A catch during ticks 6–9 takes him straight into the piledriver.'),
    ('SPD_AIR_WHIFF','Air attempt','NEUTRAL B  /  AIR',.63,'Only a grounded grip starts the throw. Landing within the opening six ticks still arms a ground catch.'),
    ('LARIAT_GROUND','Double Lariat','DOWN B  /  RIGHT',.51,'Full stick right during the spin. Switch builds to compare travel. Releasing the stick stops the drive.')]
def demonstration(v):
    folder=D/v
    body=dict(mesh=geometry(folder/'Zangief'),clips={})
    for k,*_ in MOVES:
        w=frames(folder/'Zangief',k)[:,:,[2,1,0]]*1.08
        w[:,:,2]*=-1
        if k=='LARIAT_GROUND':
            path=read(folder/'steering.json')['(1, 80)']
            w[:,:,0,3]+=(np.cumsum([0]+path)-180)[:,None]
        body['clips'][k]=dict(world=floats(w),n=len(w))
    return body

def measurements(v):
    # Measure the silhouettes on packed vertices, not just the centers of the feet.
    folder=D/v;pkg=folder/'Zangief'
    verts=np.frombuffer(base64.b64decode(geometry(pkg)['verts']),'<f4').reshape(-1,4)
    def bounds(w,j):
        xyz=verts[verts[:,0]==j,1:]
        world=w[:,j,1] @ np.column_stack([xyz,np.ones(len(xyz))]).T
        return world.min(1),world.max(1)
    kick=frames(pkg,'FAIR')[9:21]
    gap=bounds(kick,19)[0]-bounds(kick,24)[1]
    def vertical(j,h):
        axis=kick[:,j,:,3]-kick[:,h,:,3]
        return float(np.max(np.degrees(np.arccos(np.clip(abs(axis[:,1])/np.linalg.norm(axis,axis=1),0,1)))))
    stats={'boot_gap':[round(float(x),2) for x in gap],
           'shoulder_angle':vertical(4,10),'hip_angle':vertical(16,21)}
    for k in ['SPD_START','SPD_AIR_WHIFF','NAIR']:
        a=frames(pkg,k)
        stats[k]=[round(float(t),2) for t in np.linalg.norm(a[:,6,:,3]-a[:,12,:,3],axis=1)]
    q=frames(pkg,'DSMASH')
    stats['sweep']=[round(float(q[t,j,2,3]),2) for j,t in [(24,12),(24,15),(19,24),(19,27)]]
    return stats

def compare(v):
    out=D/v
    bodies=[demonstration(version) for version in (v,'Z09a')]
    report={ver:measurements(ver) for ver in ('Z09a',v)}
    (out/'playtest-checks.json').write_text(json.dumps(report,indent=2))
    print('Dropkick gap, clasp, sweep',report[v]['boot_gap'],report[v]['SPD_START'][13:18],report[v]['sweep'])
    info=[]
    for k,title,control,scale,hint in MOVES:
        n=bodies[0]['clips'][k]['n']
        assert n==bodies[1]['clips'][k]['n']
        info.append(dict(slot=k,title=title,input=control,scale=scale,hint=hint,n=n,pair=False,start=0))
    meta=dict(actors=bodies,width=720,height=570,ground=537,solo=True,list=info)
    html=Path(__file__).with_name('ringside.html').read_text(encoding='utf8')
    html=html.replace('Z08b · previous','Z09a · previous').replace('@@version',v)
    note=('Silent offline comparison. Each tick uses the exported body at match scale. The lariat uses accumulated world velocity from the compiled physics on a flat floor with full right input. '
          'The other actions stay centered. Actual stage movement, collisions, sound and hit effects need a match.')
    html=html[:html.index('<footer>')]+'<footer>'+note+html[html.index('</footer>'):]
    html=html.replace('@@raster',RASTER.read_text()).replace('@@data',json.dumps(meta,separators=(',',':')))
    (out/'Playtest.html').write_text(html,encoding='utf8')
    tiles=[];reels=[]
    for move,tick in zip(info,[14,12,25,13,17,26]):
        k=move['slot'];n=move['n']
        pics=[]
        for i in range(0,n,18):
            batch=[(0,k,t,0) for t in range(i,min(n,i+18))]
            pics.extend(render(bodies[:1],batch,364,276,move['scale']*.472))
        before,after=render(bodies,[(1,k,tick,0),(0,k,tick,0)],342,264,move['scale']*.44)
        for image,build in [(before,'Z09a'),(after,v)]:
            ImageDraw.Draw(image).text((10,7),build+'    '+move['title']+'   /   '+str(tick),fill='#ffcb70' if build==v else '#97b6ce',font=ImageFont.truetype('arialbd.ttf',14))
        tiles.extend((before,after))
        reels.append(pics)
    board(out/'changes.png',tiles,4)
    # Synchronized slow-motion contact sheet, one row for each input family.
    loop=[];length=max(map(len,reels))
    for tick in range(length):
        page=Image.new('RGB',(748,954),'#0a0f18')
        draw=ImageDraw.Draw(page)
        for i,(item,pics) in enumerate(zip(info,reels)):
            x=6+(i%2)*372;y=3+(i//2)*316
            draw.rectangle((x,y+6,x+4,y+26),fill='#f24936')
            draw.text((x+12,y+4),item['title'].upper(),font=ImageFont.truetype('arialbi.ttf',19),fill='#fff5df')
            draw.text((x+360,y+16),item['input'],font=ImageFont.truetype('arialbd.ttf',12),anchor='rm',fill='#ffcb70')
            page.paste(pics[min(tick,len(pics)-1)],(x,y+34))
            draw.rectangle((x,y+309,x+int(363*min(1,(tick+1)/len(pics))),y+310),fill='#ee5038')
        loop.append(page)
    timing=([70,60,70]*(length//3+1))[:length];timing[-1]+=300
    loop[0].save(out/'playtest.gif',save_all=True,append_images=loop[1:],duration=timing,loop=0,disposal=2)

if __name__=='__main__':
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    poses(sys.argv[1])
    if '--poses' not in sys.argv:compare(sys.argv[1])
