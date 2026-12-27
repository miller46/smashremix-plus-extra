"""One four-port Dream Land scene per case. No graphics, Project64 or live controllers."""
from package import ROOT,D,read,save
import sys, os, inspect
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests')]
import check_throw_pair as native
from tests.blitz_mips import symbols


def scene(folder,key):
    out=folder/'candidate'
    info=read(out/'build.json')
    labels=symbols(out/'symbols.log')
    # P1 faces right towards P2, P3 also faces right with P4 behind him.
    # Use the original scene init, changing only the roster and spawn points.
    src=inspect.getsource(native.prepare)
    rear=key=='sweep'
    for old,new in [('own, opponent, 0, 8','own, opponent, own, 8'),
                    ('(-200, -200 + separation * facing, -1500, 1500)',
                     '(-690, -450, 690, 450)' if rear else '(-690, -450, 450, 690)')]:
        assert src.count(old)==1
        src=src.replace(old,new)
    env=dict(vars(native))
    exec(src,env)
    q,run,players,rom=env['prepare'](out,'Boris',8 if rear or key=='rise' else 0,240,1)
    def step():
        run(0x8000a5e4)
        assert all(q.read(o+0x84)==p for o,p in players)
        return [dict(a=hex(q.read(p+0x24)),d=q.read(p+0x2c),frame=round(q.float_at(o+0x78),2),
                     facing=q.read(p+0x44),weapon=q.read(p+0xadc),x=round(q.float_at(q.read(o+0x74)+0x1c),2))
                for o,p in players]
    for t in range(25):
        ready=step()
        if t>=2 and all(x['a']=='0xa' for x in ready):break
    assert all(x['a']=='0xa' for x in ready)
    for o,p in players:run(0x800e7f68,o)
    ticks=[]
    result=dict(rom=rom,scene=key,initial=ready,ticks=ticks,passed=False)
    def capture():
        save(out/(key+'.json'),result)
    def frame():
        s=step()
        if len(ticks)%7==0 or any((v['a'],v['d'],v['weapon'])!=(old['a'],old['d'],old['weapon'])
                for v,old in zip(s,ticks[-1] if ticks else ready)):
            native.log(key,len(ticks)+1,[(v['a'],v['d'],v['frame'],v['weapon']) for v in s])
        ticks.append(s)
        return s
    try:
        if key=='slap':
            for o,p in players[::2]:
                q.write(p+0xadc,9)
                run(labels['BorisDSP.initial_ground_'],o)
            for _ in range(25):
                if all(v['a']=='0xa' for v in frame()[::2]):break
            assert all(v['weapon']==10 and v['a']=='0xa' for v in ticks[-1][::2])
            for o,p in players[::2]:
                run(labels['BorisNSP.initial_ground_'],o)
                assert q.read(p+0x24)==0xec
            expected=[14,14]
        elif key=='sweep':
            for o,p in players[::2]:
                run(0x80150760,o)
                assert q.read(p+0x24)==0xd0
            expected=[16,14]
        elif key=='jab':
            expected=[3,3]
        elif key=='rise':
            for (o,p),pc in zip(players[::2],(0x8014fa50,0x801505f0)):run(pc,o)
            expected=[11,18]
        else:raise ValueError(key)
        for tick in range(95):
            if key=='jab':
                for port in (0,2):
                    for i,on in enumerate((tick==0,tick==0,tick==0,tick==1)):
                        q.write(0x80045228+10*port+2*i,0x8000 if on else 0,2)
            s=frame()
            if key in ('jab','rise') and all(v['d'] for v in s[1::2]):break
            if tick>2 and all(v['a']=='0xa' for v in s[::2]):break
        if key in ('sweep','slap'):assert all(v['a']=='0xa' for v in s[::2]),s
        assert [x['d'] for x in s[1::2]]==expected,s
        result['contacts']=[next(i+1 for i,f in enumerate(ticks) if f[j]['d']) for j in (1,3)]
        if rear:assert result['contacts'][0]<result['contacts'][1]
        if key=='slap':assert all(v['weapon']==10 for v in s[::2])
        result['passed']=True
    finally:
        capture()
    native.log('PASS',key,result['contacts'])


if __name__=='__main__':
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    contacts=D/sys.argv[1]/'candidate/contacts.json'
    if contacts.exists() and read(contacts)['misses']:
        raise SystemExit('Candidate has unresolved close-range misses. Rebuild before starting another scene.')
    for case in sys.argv[2:]:scene(D/sys.argv[1],case)
