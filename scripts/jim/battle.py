"""Dream Land CPU-only scheduler fixture. Uses compiled files, no display or device input."""
import inspect
import json
import os
import sys
from source import ROOT, NAME, WORK, write
sys.path[:0]=[str(ROOT),str(ROOT/'scripts'),str(ROOT/'tests')]
import check_throw_pair as native
from tests.blitz_mips import symbols


def run_match(out):
    assert os.getenv('BLITZ_HEAVY_LOCK_HELD')=='1'
    dest=out/'candidate'
    info=json.loads((dest/'build.json').read_bytes())
    lab=symbols(dest/'logfile.log')
    # Provide the original verification fixture's filenames and adapt its P3 and spawn points.
    working=out/'battle'
    working.mkdir(exist_ok=True)
    for old,new in [(info['rom'],'ssb64asm_extra.z64'),('logfile.log','symbols.log')]:
        if not (working/new).exists():os.link(dest/old,working/new)
    write(working/'build.json',dict(rom_sha256=info['sha256'],symbols_sha256=info['symbols'],
                                   packages={NAME.upper():info['id']}))
    src=inspect.getsource(native.prepare)
    assert 'own, opponent, 0, 8' in src and '(-200, -200 + separation * facing, -1500, 1500)' in src
    src=src.replace('own, opponent, 0, 8','own, opponent, own, 8')
    src=src.replace('(-200, -200 + separation * facing, -1500, 1500)','(-1550, -750, 360, 840)')
    env=dict(vars(native))
    exec(src,env)
    q,run,players,digest=env['prepare'](working,NAME,0,480,1)
    assert digest==info['sha256']
    def step():
        run(0x8000a5e4)
        return [dict(action=hex(q.read(p+0x24)),pct=q.read(p+0x2c),
                x=round(q.float_at(q.read(o+0x74)+0x1c),2),y=round(q.float_at(q.read(o+0x74)+0x20),2),
                t=q.float_at(o+0x78),air=q.read(p+0x14c)) for o,p in players]
    for i in range(25):
        ready=step()
        if i>1 and all(r['action']=='0xa' for r in ready):break
    else:raise AssertionError(ready)
    for o,p in players:run(0x800e7f68,o)
    if 'JimSuits.update_' in lab:
        for i,(o,p) in enumerate(players[::2]):
            table=q.read(q.read(p+0x9c8)+0x348)
            assert q.read(table)==0x4a494d34
            data=q.read(q.read(p+0x9c8)+0x34c)
            assert 0x80000000<=data<0x80800000 and q.read(q.read(data),1)==0xe7,hex(data)
            q.write(p+0x10,i+1,1)
            run(lab['JimSuits.update_'],p)
            assert q.read(q.read(p+0x900)+0x50)==q.read(table+16+64*(i+1)+4)
    def begin(k,move):
        run(lab[NAME+'.JimB.'+move+'_g_'],players[k][0])
    begin(0,'gun')
    begin(2,'whip')
    rows=[ready]
    emissions=[]
    read=q.read
    def observe(address,size=4,instruction=False):
        if instruction and address==0x801655C8 and q.r[5]==lab[NAME+'.JimB.bolt']:
            if not emissions or emissions[-1]!=tick:emissions.append(tick)
        return read(address,size,instruction=instruction)
    q.read=observe
    for tick in range(1,156):
        if tick==22:
            assert rows[-1][0]['action']=='0xa',rows[-1][0]
            begin(0,'spin')
        # P3 follows the whip with a real pad press, hold and release. No
        # replacement for the constructor or the repeat decision in this scene.
        if 52<=tick<=77:
            for i,on in enumerate((tick<76,tick==52,tick==52,tick==76)):
                q.write(0x80045228+20+2*i,0x4000 if on else 0,2)
        row=step()
        rows.append(row)
        if tick%4==0 or tick in (1,6,7,16,17,22):
            native.log(tick,[(p['action'],p['pct'],p['y'],p['t']) for p in row])
            write(working/'samples.json',rows)
        if tick>78 and all(p['action']=='0xa' for p in row[::2]):break
    delta=max(r[0]['y'] for r in rows)-ready[0]['y']
    result=dict(sha256=digest,rows=rows,rise=delta,Mario=rows[51][1]['pct'],Kirby=rows[51][3]['pct'],
                constructor_ticks=emissions)
    write(working/'trace.json',result)
    assert result['Mario']==2 and result['Kirby'] in (11,14),rows[51]
    assert len(emissions)>=4 and emissions[0]<10 and emissions[1]>52,emissions
    assert all(b-a==7 for a,b in zip(emissions[1:],emissions[2:])),emissions
    assert 880<delta<1400 and any(r[0]['action']=='0x3a' for r in rows)
    assert all(p['action']=='0xa' for p in row[::2]),row
    write(dest/'battle.json',result)
    native.log('Ray, whip and helicopter',row,delta)


if __name__=='__main__':run_match(WORK/sys.argv[1])
