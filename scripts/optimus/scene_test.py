"""Run two compiled Optimus actors on the Dream Land scheduler. No video or device I/O."""
from pathlib import Path
import os,json,sys,inspect
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts'),str(ROOT/'tests')]
import check_throw_pair as native
from tests.blitz_mips import symbols

def scene(out):
    assert os.getenv('BLITZ_HEAVY_LOCK_HELD')=='1'
    d=out/'candidate'
    labels=symbols(d/'symbols.log')
    report=json.loads((out/'fighters/Optimus/displays.json').read_bytes())
    receipt=json.loads((d/'build.json').read_bytes())
    src=inspect.getsource(native.prepare)
    src=src.replace('own, opponent, 0, 8','own, opponent, own, 8').replace('(-200, -200 + separation * facing, -1500, 1500)','(-1500,-1130,360,730)')
    env=dict(vars(native))
    exec(src,env)
    q,run,players,digest=env['prepare'](d,'Optimus',0,370,1)
    assert digest==receipt['rom_sha256']
    def step():
        run(0x8000a5e4)
        return [dict(a=q.read(p+0x24),pct=q.read(p+0x2c),x=round(q.float_at(q.read(o+0x74)+0x1c),2),
                y=round(q.float_at(q.read(o+0x74)+0x20),2),t=q.float_at(o+0x78)) for o,p in players]
    for i in range(25):
        ready=step()
        if i>1 and all(r['a']==10 for r in ready):break
    else:raise AssertionError(ready)
    for o,p in players:run(0x800e7f68,o)
    rows=[]
    for o,p in players[::2]:
        anchor=q.read(q.read(p+0x9c8)-0x42c)
        base=anchor-report['displays']['Robot']['6']
        print('actor',hex(p),'anchor',hex(anchor),'expected',hex(q.read(q.read(p+0x910)+0x50)),hex(base),flush=True)
        assert anchor==q.read(q.read(p+0x910)+0x50) and 0x80000000<=base<0x80800000
        run(labels['Prime.down_'],o)
        assert q.read(p+0x24)==0xe6
    for tick in range(1,100):
        row=step()
        rows.append(row)
        if tick in (1,10,11,13,32,54):
            for o,p in players[::2]:
                run(labels['PrimeLook.update_'],p)
                joint=report['displays']['Robot']['6']
                base=q.read(q.read(p+0x9c8)-0x42c)-joint
                addr=q.read(q.read(p+0x8fc)+0x50)-base
                exp=report['displays']['Truck']['1'] if q.float_at(o+0x78)>=11 or q.read(p+0x24)==0xe7 else report['displays']['Robot']['1']
                assert addr==exp,(tick,hex(addr),hex(exp))
        if tick%5==0 or tick==1:
            print(tick,[(hex(r['a']),r['pct'],r['x'],r['t']) for r in row],flush=True)
            (d/'drive-samples.json').write_text(json.dumps(rows))
        if tick>=54 and all(x['a']==0xe7 for x in row[::2]):break
    assert all(r['a']==0xe7 for r in rows[-1][::2])
    assert all(r['pct']>0 for r in rows[-1][1::2])
    assert all(r['pct']==0 for r in rows[-1][::2])
    for o,p in players[::2]:
        q.write(p+0x1be,q.read(p+0x1b6,2),2)
        run(labels['Prime.main_'],o)
        q.write(p+0x1be,0,2)
        assert q.read(p+0x24)==0xe9
    for i in range(23):rows.append(step())
    assert all(r['a']==10 for r in rows[-1][::2]),rows[-1]
    (d/'drive.json').write_text(json.dumps(dict(rom=digest,rows=rows,passed=True)))
    print('Both cabs landed hits and returned to control',flush=True)

if __name__=='__main__':
    out=ROOT/'artifacts/optimus'/sys.argv[1]
    scene(out)
