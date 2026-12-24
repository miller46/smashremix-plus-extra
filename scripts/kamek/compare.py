"""K6 vs candidate. Match camera, floor and pose time using the two packed actors."""
from review import *
def previous():
    code=(OUT/'K6/index.html').read_text(encoding='utf8')
    return json.loads(code.split('const cfg=',1)[1].split(', draw=study(cfg)',1)[0])['actors'][0]

def measure(team):
    pts=np.frombuffer(base64.b64decode(team['mesh']['verts']),'<f').reshape(-1,4)
    trot={}
    for slot,clip in team['clips'].items():
        if not (slot.startswith(('WALK','RUN')) or slot in ('IDLE','DASH','TURN','CROUCH','CROUCH_IDLE')):continue
        world=np.frombuffer(base64.b64decode(clip['world']),'<f').reshape(-1,25,3,4)
        feet=[]
        for j in (19,24):
            local=pts[pts[:,0]==j,1:]
            y=world[:,j,1]@np.c_[local,np.ones(len(local))].T
            feet.append(np.min(y,axis=1))
        floor=np.min(feet,axis=0)
        trot[slot]=dict(samples=len(floor),low=float(floor.min()),high=float(floor.max()),
                  suspended=int((floor>1).sum()),buried=int((floor< -1).sum()),highest_sole=float(np.max(feet)))
    return trot

def compare(folder):
    from tests.blitz_mips import symbols,CompiledRom
    def burst(version):
        r=next(version.glob('*.z64'))
        assert sha(r)==read(version/'build.json')['sha256']
        names=symbols(version/'logfile.log')
        start=names['KamekHex.burst']
        size=names['KamekRecoveryData.usp_ground']-start
        assert size>0
        return CompiledRom(r).block(start,size)
    baseline=burst(OUT/'K6')
    latest=burst(folder)
    assert latest==baseline
    print('Down B moveset unchanged across',len(latest),'bytes')
    old=previous()
    rows=read(PKG/'animation_sources.json')['bindings']
    team=actor(clips={s:decode(s,r) for s,r in rows.items()})
    before,after=map(measure,(old,team))
    report=dict(rom_sha256=read(folder/'build.json')['sha256'],old=before,new=after,
                burst_matches_K6=True,burst_bytes=len(latest),burst_sha256=hashlib.sha256(latest).hexdigest())
    write(folder/'soles.json',report)
    for s,r in after.items():
        print(s,'old',round(before[s]['low'],2),round(before[s]['high'],2),'new',round(r['low'],2),round(r['high'],2))
        assert r['suspended']==r['buried']==0
    assert after['IDLE']['highest_sole']<1
    sections={'Footwork':[('IDLE',0,-90),('IDLE',66,-26),('WALK_FAST',9,-90),('RUN',5,-90),('RUN',14,-90)],
        'Recovery':[('USP_AIR',i,-90) for i in (4,9,16,26,35)],
        'Burst':[('HEX_GROUND',i,-90) for i in (3,7,9,12,16)]}
    for key,slots in sections.items():
        frames=[(i,*row) for i in (0,1) for row in slots]
        names=[('K6' if i==0 else folder.name)+'   '+s+' '+str(t) for i,s,t,d in frames]
        sheet(raster([old,team],frames,250,.28 if key=='Footwork' else .204,.79),5,folder/(key+'-compare.png'),names)
if __name__=='__main__':
    lease();compare(OUT/sys.argv[1])
