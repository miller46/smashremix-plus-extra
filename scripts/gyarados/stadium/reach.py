"""Test three idle samples of every fighter in both directions against scaled attacks."""
from review import *

def coverage(routes,roster):
    attacker=roster['GYARADOS']
    size=attacker['scale']
    # Project each pulse through the full stream from its own release pose.
    lips=(decode('RAGE_GROUND')[[10,16,22],8]@np.r_[(tip-xyz[8])@R[8],1])*size
    x,y,z=lips[0]
    r=struct.unpack_from('>H',(PKG/'rage.bin').read_bytes(),0x24)[0]/2
    assert r==290 and np.all((150<lips[:,1])&(lips[:,1]<460)),(lips,r)
    # The projectile callback centers depth, even if the head has yaw.
    shots=[np.array([[0,y,z+108*t,r] for t in range(29)]) for _,y,z in lips]
    groups={}
    for name,row in routes.items():
        if name.endswith('AIR'):continue
        hits=list(row['volumes'].values())
        if name in ('USMASH','USP_GROUND','GRAB','BEAM_GROUND','DSMASH'):
            hits=hits[:1] # opening contact, before any movement
        groups[name]=np.vstack(hits)
    for tick,fire in zip((10,16,22),shots):groups['LEVEL_WATER_'+str(tick)]=fire
    groups['HYDRO_PUMP']=np.vstack([groups['RAGE_GROUND'],*shots])
    for tick in ('19','27'):
        groups['WHIRLPOOL_'+tick]=np.array(routes['BEAM_GROUND']['volumes'][tick])
    results={}
    for name,hits in groups.items():
        edges={}
        gaps={};samples=0
        for fighter,data in roster.items():
            close=attacker['jostle']+data['jostle']
            distances=[*range(350,551,25),close]
            if name=='HYDRO_PUMP':distances.extend(range(575,3701,25))
            if name.startswith('LEVEL_WATER_'):
                distances=list(range(int(hits[0,2]),3701,50))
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
            if fighter in ('KIRBY','MARIO') and name in ('GRAB','JAB_1','USMASH','FSMASH','DTILT','HYDRO_PUMP','BEAM_GROUND','WHIRLPOOL_19','WHIRLPOOL_27','USP_GROUND'):
                # Sample through the tip and one more body step on flat ground.
                # Report the last common overlap, pockets and first certain miss.
                grid=np.arange(350,5501,25)
                probe=grid[:,None,None,None,None]
                touch=((probe>=lo)&(probe<=hi)).any(axis=(-1,-2))
                every=grid[touch.all(axis=(1,2))]
                some=grid[touch.any(axis=(1,2))]
                assert len(every) and some[-1]+100<5500
                edges[fighter]=dict(common_tip=int(every[-1]),miss=int(some[-1]+100),
                    pockets=[int(k) for k in grid if k<every[-1] and k not in every])
            where=np.array(distances)[:,None,None,None,None]
            ok=((where>=lo)&(where<=hi)).any(axis=(-1,-2))
            samples+=ok.size
            if not ok.all():gaps[fighter]=sorted(set(where.flatten()[np.where(~ok)[0]].tolist()))
        results[name]=dict(fighters=len(roster)-len(gaps),checks=samples,misses=gaps,edges=edges)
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
    assert set(report['routes']['BEAM_GROUND']['active'])==set([*range(11,16),*range(19,24),*range(27,32)])
    assert report['routes']['USMASH']['active'][0]==13
    assert len(results)==27
    assert all(not r['misses'] for r in results.values())
    print(sum(r['checks'] for r in results.values()),'standing overlap samples passed')
