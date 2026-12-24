"""Test three idle samples of every fighter in both directions against scaled attacks."""
from review import *

def coverage(routes,roster):
    attacker=roster['DRAGONITE']
    size=attacker['scale']
    # Use the installed projectile header. Level fire in open space only.
    x,y,z=(decode('RAGE_GROUND')[14,8]@np.r_[(tip-xyz[8])@R[8],1])*size
    r=struct.unpack_from('>H',(PKG/'rage.bin').read_bytes(),0x24)[0]/2
    assert r==160 and 213<y<310
    fire=[[x,y,z+54*t,r] for t in range(55)]
    groups={}
    for name,row in routes.items():
        if name.endswith('AIR'):continue
        hits=list(row['volumes'].values())
        if name in ('USMASH','USP_GROUND','GRAB','BEAM_GROUND','DSMASH'):
            hits=hits[:1] # opening contact, before any movement
        groups[name]=np.vstack(hits)
    groups['LEVEL_FIRE']=np.array(fire)
    groups['DRAGON_RAGE']=np.vstack([groups['RAGE_GROUND'],fire])
    for tick,hits in routes['BEAM_GROUND']['volumes'].items():
        if int(tick)>27:groups['BEAM_'+str(tick)]=np.array(hits)
    results={}
    for name,hits in groups.items():
        gaps={};samples=0
        for fighter,data in roster.items():
            close=attacker['jostle']+data['jostle']
            distances=[*range(350,551,25),close]
            if name.startswith('BEAM_') or name=='DRAGON_RAGE':distances.extend(range(575,3701,25))
            if name=='LEVEL_FIRE':distances=list(range(950,3701,50))
            # Intersect each pair of spheres along the forward axis to get
            # the interval of opponent positions where that pair overlaps.
            b=np.array(data['frames'])[:,None,:,None,:]
            a=hits[None,None,None,:,:]
            sign=np.array([-1,1])[None,:,None,None]
            dy=a[...,1]-b[...,1]
            dx=a[...,0]-sign*b[...,0]
            span2=(a[...,3]+b[...,3])**2-dy**2-dx**2
            dz=a[...,2]-sign*b[...,2]
            span=np.sqrt(np.maximum(0,span2))
            lo=np.where(span2>=0,dz-span,np.inf)
            hi=dz+span
            where=np.array(distances)[:,None,None,None,None]
            ok=((where>=lo)&(where<=hi)).any(axis=(-1,-2))
            samples+=ok.size
            if not ok.all():gaps[fighter]=sorted(set(where.flatten()[np.where(~ok)[0]].tolist()))
        results[name]=dict(fighters=len(roster)-len(gaps),checks=samples,misses=gaps)
        print(name,results[name]['fighters'],list(gaps.items())[:5])
    return results

if __name__=='__main__':
    lease()
    folder=OUT/sys.argv[1]
    report=read(folder/'contact.json')
    assert report['sha256']==sha(next(folder.glob('*.z64')))
    results=coverage(report['routes'],read(folder/'roster.json'))
    write(folder/'reach.json',dict(sha256=report['sha256'],tests=results,
        scope='Static 3D overlap on flat ground. Three idle samples, two facings, no game response.'))
    assert set(report['routes']['BEAM_GROUND']['active'])==set(range(27,40))
    assert report['routes']['USMASH']['active'][0]==13
    assert len(results)==35
    assert all(not r['misses'] for r in results.values())
    print(sum(r['checks'] for r in results.values()),'standing overlap samples passed')
