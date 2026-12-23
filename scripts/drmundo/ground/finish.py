"""Run each common update into its unbuffered grounded return request.
The grounded clock, no input, status resource loader and next player tick are supplied.
"""
from native import *
results=[]
for slot,r in g['actions'].items():
    for side in (-1,1):
        c=control(side)
        c.traps.pop(0x800dee54,None)
        c.traps[0x800e0830]=lambda cpu:None
        c.write(FP+0x9c4,L['Character.DRMUNDO_character_struct'])
        c.write(FP+0x14c,0)
        f.begin(c,r['action'])
        end=r['marks']['END']
        for t in range(1,end+1):
            step(c,t)
            c.float_at(O+0x78,t if t<end else 0.)
            c.run(r['callbacks'][0],a0=O,limit=100000)
            expected=29 if slot=='DTILT' else 10
            assert c.statuses==([expected] if t==end else []),(slot,t,c.statuses)
        assert not any(c.read(FP+0x294+i*0xc4) for i in range(4))
        results.append([slot,side,end,c.statuses[0]])
print('All',len(results),'ground finisher requests passed')
save(d/'finish.json',dict(sha256=g['sha256'],finishes=results))
