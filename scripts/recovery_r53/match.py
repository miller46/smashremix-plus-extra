"""Four-port Dream Land. Feed the real controller structures for both jab strings."""
from build import ROOT,D,C,b,read,write
import runpy
import sys


def exercise(scene,key):
    jab=key=='taps'
    attackers=('Achilles','Scorpion') if jab else ('Blitz','Gyarados')
    q,run,players,ready,step=scene['pair'](*attackers,0,key)
    assert ready[1]['kind']==0 and ready[3]['kind']==8
    if not jab:
        for (o,p),(pc,act) in zip(players[::2],((0x8014f670,0xc0),(0x8014ffe0,0xcc))):
            run(pc,o)
            assert q.read(p+0x24)==act
    ticks=[]
    output=C/(key+'.json')
    data=dict(rom=scene['info']['rom_sha256'],fighters=attackers,start=ready,ticks=ticks,passed=False)
    starts=[]
    for t in range(1,91 if jab else 21):
        if jab:
            for port in (0,2):
                stop=(len(starts)>=3 or t>55) if port==0 else any(f[2]['action']=='0xbf' for f in ticks)
                down=not stop and (t-1)%3==0
                up=bool(q.read(0x80045228+10*port,2)) and not down
                for i,on in enumerate((down,down,down,up)):
                    q.write(0x80045228+10*port+2*i,0x8000 if on else 0,2)
        s=step()
        for (o,p),f in zip(players,s):
            f.update(frame=round(q.float_at(o+0x78),3),tap=q.read(p+0x1be,2),main=hex(q.read(p+0x9d4)))
        if jab and s[0]['action']=='0xdc' and (ticks[-1][0]['action']!='0xdc' or ticks[-1][0]['frame']>s[0]['frame']):
            starts.append(t)
        ticks.append(s)
        print(key,t,[(x['action'],x['percent'],x['frame'],x['tap']) for x in s],flush=True)
        if (jab and (len(starts)>=3 or t>55) and s[0]['action']=='0xa') or (not jab and all(x['percent'] for x in s[1::2])):
            break
    write(output,data)
    if jab:
        assert all(any(z[j]['action']==k for z in ticks) for k in ('0xbe','0xbf') for j in (0,2))
        data['thrusts']=starts
        assert len(starts)>=2 and ticks[-1][0]['action']=='0xa',starts
        assert ticks[-1][1]['percent'] and ticks[-1][3]['percent']>=3
    else:
        assert ticks[-1][1]['percent']==19 and ticks[-1][3]['percent']>0
    data['passed']=True
    write(output,data)


if __name__=='__main__':
    b.lease()
    key=sys.argv[1]
    sys.argv=['scenes',str(D)]
    exercise(runpy.run_path(str(ROOT/'scripts/contact_r49/scenes.py')),key)
