"""Drive a miss, every catch frame, the native timer, immediate throws and regrabs."""
from native import *
results=[]
paths={}
for side in (1,-1):
    enter(side,26)
    for s in ('THROW_F','THROW_B'):
        for tick,delay in [(10,0),(11,36),(12,5),(13,58)]:
            result,path=attempt(side,s,delay,tick)
            results.append(result)
            if tick==11 and side==1:paths.update(path)
        print('four contact times',side,s,flush=True)
    for s in ('THROW_F','THROW_B'):
        for size,partner in [(.8,1.25),(1.3,.73)]:
            result,path=attempt(side,s,8,11,size,partner)
            results.append(result)
    result,path=attempt(side,'THROW_F',60,10)
    results.append(result)
    if side==1:paths['GRAB_HOLD']=path['GRAB_HOLD']
    assert len(path['GRAB_HOLD'])==59
    print('two size contrasts and timeout',side)
    c,p,nodes=enter(side,10)
    inspect(c,nodes,0)
    for off,value in [(FP+0x24,169),(FP+8,0),(FP+0x840,0),(FP+0xb18,61),(nodes[-1]+4,V)]:
        old=c.read(off)
        c.write(off,value)
        w=len(c.writes)
        run(c,0x9d4)
        assert len(c.writes)==w
        c.write(off,old)
    c.write(FP+0xb18,0)
    inspect(c,nodes,60)
    c.run(0x8014af2c,a0=O)
    assert c.read(FP+0x840)==c.read(VFP+0x844)==0 and not c.damage
print('All',len(results),'captures, launches, recoveries and next searches passed')
save(d/'path.json',paths)
save(d/'chains.json',dict(sha256=g['sha256'],misses=2,stale_controls=10,runs=results))
