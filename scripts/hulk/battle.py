"""Replay controller input through an offline Dream Land scheduler."""
import inspect
import json
import os
import sys
from source import ROOT, NAME, WORK, write

sys.path[:0]=[str(ROOT),str(ROOT/'scripts'),str(ROOT/'tests')]
import check_throw_pair as native
from tests.blitz_mips import symbols


def run_match(out,throws=False):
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
    # Reuse the checked-out R44 stage fixture with a second Hulk and two lanes.
    src=inspect.getsource(native.prepare)
    assert 'own, opponent, 0, 8' in src and '(-200, -200 + separation * facing, -1500, 1500)' in src
    src=src.replace('own, opponent, 0, 8','own, opponent, own, 8')
    starts=(-1350,-1010,1010,1350) if throws else (-1440,-940,310,635)
    src=src.replace('(-200, -200 + separation * facing, -1500, 1500)',str(starts))
    env=dict(vars(native))
    exec(src,env)
    q,run,players,digest=env['prepare'](working,NAME,0,480,1)
    assert digest==info['sha256']
    sounds=[]
    # The scheduler has no audio device. Observe the FGM calls before its
    # normal silent audio stub. A request is distinct from mixer playback.
    stub=q.traps[0x800269C0]
    def sound(cpu):
        sounds.append([step.tick,hex(cpu.r[4])])
        return stub(cpu)
    q.traps[0x800269C0]=sound
    def step():
        step.tick+=1
        run(0x8000a5e4)
        state=[dict(action=hex(q.read(p+0x24)),pct=q.read(p+0x2c),
                x=round(q.float_at(q.read(o+0x74)+0x1c),2),y=round(q.float_at(q.read(o+0x74)+0x20),2),
                t=q.float_at(o+0x78),air=q.read(p+0x14c)) for o,p in players]
        for i in (0,2):
            _,p=players[i]
            row=state[i]
            if row['action'] in ('0xe4','0xe5'):
                run(lab['HulkUniforms.update_'],p)
                table=q.read(q.read(q.read(p+0x9c8)+0x348)+28)
                carried=[q.read(q.read(p+x)+0x50) for x in (0x8f8,0x910,0x928)]
                row['flag']=q.read(p+0x180)
                row['facing']=1 if q.read(p+0x44)==1 else -1
                if row['flag']:
                    index=1 if row['facing']==1 else 2
                    assert carried==[q.read(table+12*index+4*j) for j in range(3)]
        return state
    step.tick=0
    for i in range(25):
        ready=step()
        if i>1 and all(r['action']=='0xa' for r in ready): break
    else: raise AssertionError(ready)
    for o,p in players:
        run(0x800e7f68,o)
    for i,(o,p) in enumerate(players[::2]):
        table=q.read(q.read(p+0x9c8)+0x348)
        assert q.read(table)==0x484c4b31
        q.write(p+0x10,i+1,1)
        run(lab['HulkUniforms.update_'],p)
        assert q.read(q.read(p+q.read(table+32,2))+0x50)==q.read(table+64+32*(i+1))
    step.tick=0
    sounds.clear()
    if throws:
        return holds(q,run,players,step,digest,working,dest,sounds)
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
        row=step()
        rows.append(row)
        if tick%5==0 or tick in (1,16,17,68):
            native.log(tick,[(p['action'],p['pct'],p['y'],p['t']) for p in row])
            write(working/'samples.json',rows)
        if tick>100 and all(p['action']=='0xa' for p in row[::2]):break
    delta=max(r[0]['y'] for r in rows)-ready[0]['y']
    result=dict(sha256=digest,rows=rows,rise=delta,Mario=rows[65][1]['pct'],Kirby=rows[65][3]['pct'],sounds=sounds)
    write(working/'trace.json',result)
    assert result['Mario']==16 and result['Kirby']==18,rows[65]
    assert rows[17][0]['t']==16 and rows[17][0]['flag']==1
    assert delta>750 and any(r[0]['action']=='0x3a' for r in rows)
    assert all(p['action']=='0xa' for p in row[::2]),row
    write(dest/'battle.json',result)
    native.log('Clap, smash and recovery',row,delta)


def holds(q,run,players,step,digest,working,dest,sounds):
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
    air=[]
    sounds.clear()
    step.tick=0
    for tick in range(80):
        if tick<=4:
            for port in (0,2):
                for i,on in enumerate((tick==2,tick==2,tick==2,tick==3)):
                    q.write(0x80045228+port*10+2*i,0x4000 if on else 0,2)
        air.append(step())
        if tick%10==0:
            native.log('Air B',tick,air[-1][::2])
        if tick>16 and all(r['action']=='0xa' for r in air[-1][::2]):
            break
    write(working/'air.json',dict(rows=air,sounds=sounds))
    for i in (0,2):
        assert any(r[i]['action']=='0xe5' and r[i]['air'] and r[i]['flag']==1
                   and r[i]['t']==16 for r in air)
        assert air[-1][i]['action']=='0xa'
    write(dest/'air.json',dict(sha256=digest,rows=air,sounds=sounds))


if __name__=='__main__':
    run_match(WORK/sys.argv[1],'--throws' in sys.argv)
