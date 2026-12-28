"""Replay controller input through an offline Dream Land scheduler."""
import inspect
import json
import os
import sys
from source import ROOT, NAME, WORK, write

sys.path[:0]=[str(ROOT),str(ROOT/'scripts'),str(ROOT/'tests')]
import check_throw_pair as native
from tests.blitz_mips import symbols


def run_match(out,throws=False,seat=False,kick=False,review=None):
    assert os.getenv('BLITZ_HEAVY_LOCK_HELD')=='1'
    dest=out/'candidate'
    info=json.loads((dest/'build.json').read_bytes())
    lab=symbols(dest/'logfile.log')
    working=out/'battle'
    working.mkdir(exist_ok=True)
    for old,new in [(info['rom'],'ssb64asm_extra.z64'),('logfile.log','symbols.log')]:
        if not (working/new).exists():
            os.link(dest/old,working/new)
    write(working/'build.json',dict(rom_sha256=info['sha256'],symbols_sha256=info['symbols'],
                                   packages={NAME.upper():info['id']}))
    # Reuse the checked-out R44 stage fixture with a second Cartman and two lanes.
    src=inspect.getsource(native.prepare)
    assert 'own, opponent, 0, 8' in src and '(-200, -200 + separation * facing, -1500, 1500)' in src
    src=src.replace('own, opponent, 0, 8','own, opponent, own, 8')
    starts=(-1350,-1010,1010,1350) if throws else (-1440,-1060,310,785)
    if seat: starts=(-680,-361,860,-992)
    if kick: starts=(-880,-557,520,995)
    if review=='pair': starts=(-1110,-710,450,772)
    if review=='spin': starts=(-680,-361,400,-992)
    src=src.replace('(-200, -200 + separation * facing, -1500, 1500)',str(starts))
    env=dict(vars(native))
    exec(src,env)
    q,run,players,digest=env['prepare'](working,NAME,2 if kick else 0,480,1)
    assert digest==info['sha256']
    def step():
        run(0x8000a5e4)
        return [dict(action=hex(q.read(p+0x24)),pct=q.read(p+0x2c),
                x=round(q.float_at(q.read(o+0x74)+0x1c),2),y=round(q.float_at(q.read(o+0x74)+0x20),2),
                t=q.float_at(o+0x78),air=q.read(p+0x14c),scale=q.float_at(q.read(p+0x8e8)+0x40),
                size=q.float_at(lab['Size.multiplier_table']+q.read(p+13,1)*4)) for o,p in players]
    for i in range(25):
        ready=step()
        if i>1 and all(r['action']=='0xa' for r in ready): break
    else: raise AssertionError(ready)
    for o,p in players:
        run(0x800e7f68,o)
    for i,(o,p) in enumerate(players[::2]):
        table=q.read(q.read(p+0x9c8)+0x348)
        assert q.read(table)==0x43544d31
        q.write(p+0x10,i+1,1)
        run(lab['CartmanUniforms.update_'],p)
        assert q.read(q.read(p+q.read(table+32,2))+0x50)==q.read(table+64+32*(i+1))
    if review:
        return smashes(q,step,digest,working,dest,review)
    if seat or kick:
        return low_attack(q,step,digest,working,dest,kick)
    if throws:
        return holds(q,run,players,step,digest,working,dest)
    def press(port,age,y):
        pad=0x80045228+10*port
        for i,on in enumerate((age==0,age==0,age==0,age==1)):
            q.write(pad+2*i,0x4000 if on else 0,2)
        q.write(pad+9,y if age==0 else 0,1)
    rows=[ready]
    for tick in range(1,171):
        if tick<=3:
            press(0,tick-1,0)
            press(2,tick-1,-80)
        if 68<=tick<=70:
            press(0,tick-68,80)
            press(2,tick-68,0)
        row=step()
        rows.append(row)
        if tick%5==0 or tick in (1,16,17,68):
            native.log(tick,[(p['action'],p['pct'],p['y'],p['size']) for p in row])
            write(working/'samples.json',rows)
        if tick>100 and all(p['action']=='0xa' for p in row[::2]):break
    delta=max(r[0]['y'] for r in rows)-ready[0]['y']
    result=dict(sha256=digest,rows=rows,rise=delta,Mario=rows[65][1]['pct'],Kirby=rows[65][3]['pct'])
    write(working/'trace.json',result)
    assert result['Mario']==14 and result['Kirby']==0,rows[65]
    assert rows[65][2]['size']==1.25 and abs(rows[65][2]['scale']-.9125)<.001
    assert rows[65][0]['size']==1.0 and row[3]['pct']>14,row
    result['grown_baton']=row[3]['pct']
    assert delta>750 and any(r[0]['action']=='0x3a' for r in rows)
    assert all(p['action']=='0xa' for p in row[::2]),row
    write(dest/'battle.json',result)
    native.log('Baton, Beefcake, enlarged baton and recovery',row,delta)


def holds(q,run,players,step,digest,working,dest):
    for o,p in players[::2]:
        run(0x80149ba8,o)
        assert q.read(p+0x24)==0xa6
    trace=[]
    issued={}
    for tick in range(1,120):
        for port,stick in [(0,80),(2,-80)]:
            owner,grabber=players[port]
            other,victim=players[port+1]
            if q.read(grabber+0x24)==0xa8 and port not in issued:
                assert q.read(grabber+0x840)==other and q.read(victim+0x844)==owner
                issued[port]=tick
            q.write(0x80045230+port*10,stick if issued.get(port)==tick else 0,1)
        row=step()
        trace.append(row)
        if tick%5==0 or tick in issued.values():
            write(working/'holds.json',trace)
            native.log('Holds',tick,[(p['action'],p['pct'],p['x']) for p in row])
        if all(p['action']=='0xa' for p in row[::2]): break
    assert all(p['action']=='0xa' for p in row[::2]) and len(issued)==2
    for port,action,damage in [(0,'0xa9',8),(2,'0xaa',9)]:
        assert trace[issued[port]-1][port]['action']==action
        assert row[port+1]['pct']==damage and row[port]['pct']==0
    assert all(q.read(fp+off)==0 for o,fp in players for off in (0x840,0x844))
    for port in (0,2):
        q.write(0x80045228+port*10,8,2)
    for _ in range(12):
        trace.append(step())
        if all(p['air'] and p['y']>0 for p in trace[-1][::2]): break
    assert all(p['air'] and p['y']>0 for p in trace[-1][::2])
    write(dest/'throws.json',dict(sha256=digest,issued=issued,rows=trace,passed=True))
    native.log('Forward, back, both jump',trace[-1])


def low_attack(q,step,digest,working,dest,kick):
    # Soft down against DK at combined push width, or smash between Mario and Kirby.
    # P3 takes an uninterrupted gulp at the same time.
    filename='kick.json' if kick else 'seat.json'
    rows=[]
    for t in range(32):
        if t<3:
            for port,button in [(0,0x8000),(2,0x4000)]:
                pad=0x80045228+10*port
                for i,on in enumerate((t==0,t==0,t==0,t==1)):
                    q.write(pad+2*i,button if on else 0,2)
                y=-45 if kick and port==0 else -80
                q.write(pad+9,y if t==0 else 0,1)
        row=step()
        rows.append(row)
        if t%4==0 or t==31:
            native.log(t,[(p['action'],p['pct'],p['x'],p['size']) for p in row])
            write(working/filename,rows)
    assert rows[0][0]['action']==('0xc9' if kick else '0xd0')
    assert row[1]['pct']==(8 if kick else 16) and row[3]['pct']==(0 if kick else 16)
    assert row[1]['x']>rows[0][1]['x']
    if not kick: assert row[3]['x']<rows[0][3]['x']
    assert row[0]['size']==1. and row[2]['size']==1.25
    assert abs(row[2]['scale']-.9125)<.001
    totals=dict(Donkey=row[1]['pct']) if kick else dict(front=row[1]['pct'],rear=row[3]['pct'])
    write(dest/filename,dict(sha256=digest,other_size=row[2]['size'],rows=rows,**totals))


def smashes(q,step,digest,working,dest,review):
    # A single tap, from idle. P1 and P3 face right in both fixtures.
    spin=review=='spin'
    inputs=[(0,0x8000,0,-80),(2,0x4000,0,80)] if spin else [
            (0,0x8000,80,0),(2,0x8000,0,80)]
    rows=[]
    for t in range(45 if spin else 31):
        if t<3:
            for port,button,x,y in inputs:
                pad=0x80045228+port*10
                for i,pressed in enumerate((t==0,t==0,t==0,t==1)):
                    q.write(pad+2*i,button if pressed else 0,2)
                q.write(pad+8,x if t==0 else 0,1)
                q.write(pad+9,y if t==0 else 0,1)
        row=step()
        rows.append(row)
        if t%5==0 or t==44:
            native.log(review,t,[(p['action'],p['pct'],p['x'],p['y']) for p in row])
            write(working/(review+'.json'),rows)
    assert [r['action'] for r in rows[0][::2]]==(['0xd0','0xeb'] if spin else ['0xcc','0xcf'])
    assert [p['pct'] for p in row]==[0,16 if spin else 18,0,16],row
    assert row[1]['x']>rows[0][1]['x']
    result=dict(sha256=digest,rows=rows,Mario=row[1]['pct'],Kirby=row[3]['pct'])
    if spin:
        assert row[3]['x']<rows[0][3]['x']
        apex=max(rows,key=lambda r:r[2]['y'])[2]
        result.update(rise=apex['y']-rows[0][2]['y'],travel=round(apex['x']-rows[0][2]['x'],2))
        assert result['rise']>1569 and result['travel']>0 and any(r[2]['action']=='0x3a' for r in rows)
    else:
        assert row[3]['y']>rows[0][3]['y']
    write(dest/(review+'.json'),result)


if __name__=='__main__':
    if '--smashes' in sys.argv:
        for test in ('pair','spin'):
            run_match(WORK/sys.argv[1],review=test)
    elif '--spin' in sys.argv:
        run_match(WORK/sys.argv[1],review='spin')
    else:
        run_match(WORK/sys.argv[1],'--throws' in sys.argv,'--seat' in sys.argv,'--kick' in sys.argv)
