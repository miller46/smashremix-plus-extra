"""Full four-port Dream Land CPU scenes on one pinned, assembled candidate."""
from pathlib import Path
import json
import math
import inspect
import os
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'scripts'), str(ROOT), str(ROOT/'tests')]
import check_throw_pair as native
from tests.blitz_mips import signed

OUT=ROOT/'artifacts/contact-r49'/sys.argv[1]/'candidate'
info=json.loads((OUT/'build.json').read_text())
assert __debug__ and os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'


def pair(one,two,target,key,second_target=8):
    # Reuse the checkout's four-player scene with the spectator pair replaced.
    # Keep Kirby on P4 by default. Contact checks can also compare two Marios.
    src=inspect.getsource(native.prepare)
    env=dict(vars(native),other=int(info['packages'][two.upper()],16),other_target=second_target)
    layout='(-690,-570,985,1105)' if key=='throws' else '(-690,-570,570,690)'
    for before,after in [('own, opponent, 0, 8','own, opponent, other, other_target'),
            ('(-200, -200 + separation * facing, -1500, 1500)',layout)]:
        assert src.count(before)==1
        src=src.replace(before,after)
    exec(src,env)
    q,run,players,sha=env['prepare'](OUT,one,target,120,1)
    assert sha==info['rom_sha256']
    def state():
        return [dict(kind=q.read(p+8),action=hex(q.read(p+0x24)),facing=signed(q.read(p+0x44)),
                     percent=q.read(p+0x2c),x=q.float_at(q.read(o+0x74)+0x1c),
                     y=q.float_at(q.read(o+0x74)+0x20),air=q.read(p+0x14c),
                     joint29=hex(q.read(p+0x95c)),catch=q.read(p+0x840),held=q.read(p+0x844))
                for o,p in players]
    def step():
        run(0x8000a5e4)
        assert all(q.read(o+0x84)==p for o,p in players)
        s=state()
        assert all(math.isfinite(x[k]) for x in s for k in ('x','y'))
        return s
    for i in range(25):
        ready=step()
        if i>=2 and all(not x['air'] and x['action']=='0xa' for x in ready):
            break
    else:
        raise ValueError(ready)
    for o,p in players:
        run(0x800e7f68,o)
    assert [p['facing'] for p in ready]==[1,-1,1,-1]
    native.log('ready',one,two,[p['x'] for p in ready])
    return q,run,players,ready,step


def scene(key):
    one,two,target={
        'throws':('Boris','Boris',10), 'up':('Boris','Boris',8),
        'jab1':('SubZero','Scorpion',0), 'jab2':('DrMundo','Skellington',0),
        'catch':('SubZero','Scorpion',0),
    }[key]
    q,run,players,ready,step=pair(one,two,target,key)
    checks={'throws':[(0x80149BA8,0xa6)]*2,'catch':[(0x80149BA8,0xa6)]*2,
            'up':[(0x8014FA50,0xc7),(0x801505F0,0xcf)]}
    for (o,p),(pc,action) in zip(players[::2],checks.get(key,[(0x8014ea44,0xbe)]*2)):
        run(pc,o)
        assert q.read(p+0x24)==action
    rows=[]
    def frame():
        s=step()
        rows.append(s)
        if len(rows)%5==0 or [v['action'] for v in s]!=[v['action'] for v in (rows[-2] if len(rows)>1 else ready)]:
            native.log(key,len(rows),[(p['action'],p['percent'],round(p['x'])) for p in s])
        return s

    def save(done=False):
        result=dict(rom=info['rom_sha256'],roster=[one,target,two,8],stage='Dream Land',
                    test=key,start=ready,ticks=rows,passed=done)
        (OUT/('scene-'+key+'.json')).write_text(json.dumps(result,indent=2))

    if key in ('up','jab1','jab2'):
        expect={'up':[0,11,0,18],'jab1':[0,3,0,3],'jab2':[0,5,0,3]}[key]
        for _ in range(23 if key=='up' else 13):
            s=frame()
        save()
        assert [x['percent'] for x in s]==expect,s
        for j in (1,3):
            assert next(f[j] for f in rows if f[j]['percent'])['percent']==expect[j]
    else:
        for tick in range(45):
            s=frame()
            for j in (0,2):
                assert s[j]['catch'] in (0,players[j+1][0])
                if s[j]['action']=='0xa7':
                    assert int(s[j]['joint29'],16)
            if [x['action'] for x in s]==['0xa8','0xac']*2:
                break
        else:
            raise AssertionError(s)
        for j in (0,2):
            assert s[j]['catch']==players[j+1][0] and s[j+1]['held']==players[j][0]
        save()
        if key=='throws':
            for port,value in ((0,-80),(2,80)):
                q.write(0x80045230+10*port,value&255,1)
            s=frame()
            for port in (0,2):
                q.write(0x80045230+10*port,0,1)
            assert [x['action'] for x in s[::2]]==['0xaa','0xa9']
            # Recover each pair as soon as the target becomes actionable.
            # Waiting for the second victim can let the first fall out of play.
            start={}
            jumped=set()
            for tick in range(100):
                for j in (0,2):
                    if j not in start and s[j]['action']=='0xa' and s[j+1]['action'] in ('0xa','0x39','0x1a'):
                        start[j]=tick
                        for port in (j,j+1):
                            q.write(0x80045228+10*port,8,2)
                s=frame()
                for j in start:
                    if j in jumped:continue
                    if all(s[p]['air'] and s[p]['y']>rows[-2][p]['y']
                           and s[p]['action'] not in ('0x39','0x1a','0xa') for p in (j,j+1)):
                        jumped.add(j)
                        for port in (j,j+1):
                            q.write(0x80045228+10*port,0,2)
                if len(jumped)==2:
                    break
            else:
                save()
                raise AssertionError((s,start,jumped))
            save()
            assert all(not x['held'] and not x['catch'] for x in s)
            assert [x['percent'] for x in s]==[0,11,0,9]
            for j,sign in ((1,-1),(3,1)):
                launch=next(f[j] for f in rows if f[j]['percent'])
                assert sign*(s[j]['x']-launch['x'])>0
                assert sum(f[j]['percent']!=g[j]['percent'] for f,g in zip(rows,rows[1:]))==1
                assert not q.read(players[j-1][1]+0x184)
            frame()
    save(True)
    native.log('PASS',key,info['rom_sha256'])


if __name__=='__main__':
    for key in sys.argv[2:]:
        scene(key)
