"""One live Dream Land update loop. P1 slams, P3 jabs, both into Kirby."""
from pathlib import Path
import json,os,inspect,sys
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts')]
from scripts import check_throw_pair as native

def run(out):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1' and __debug__
    meta=json.loads((out/'build.json').read_bytes())
    match=out/'floor-test'
    match.mkdir(exist_ok=True)
    for path,new in [(out/meta['rom'],'ssb64asm_extra.z64'),(out/'logfile.log','symbols.log')]:
        if not (match/new).exists():os.link(path,match/new)
    (match/'build.json').write_text(json.dumps(dict(meta,packages={'RODMAN':meta['id']})))
    # Run the workspace's existing fixture with a second pair in place of the spectators.
    source=inspect.getsource(native.prepare)
    for before,after in [('own, opponent, 0, 8','own, opponent, own, 8'),
            ('(-200, -200 + separation * facing, -1500, 1500)','(-690,-570,570,690)')]:
        assert source.count(before)==1
        source=source.replace(before,after)
    env=dict(vars(native))
    exec(source,env)
    cpu,call,players,rom=env['prepare'](match,'Rodman',8,120,1)
    labels=native.symbols(match/'symbols.log')
    rows=[]
    def frame():
        call(0x8000A5E4)
        assert all(cpu.read(o+0x84)==p for o,p in players)
        return [dict(action=hex(cpu.read(p+0x24)),damage=cpu.read(p+0x2c),
                     x=round(cpu.float_at(cpu.read(o+0x74)+0x1c),2),
                     y=round(cpu.float_at(cpu.read(o+0x74)+0x20),2),
                     tick=cpu.float_at(o+0x78),queued=cpu.read(p+0x17c)) for o,p in players]
    for i in range(30):
        ready=frame()
        if i>=2 and all(z['action']=='0xa' for z in ready):break
    else:raise ValueError(ready)
    for o,p in players:call(0x800e7f68,o)
    for (o,p),(pc,action) in zip(players[::2],[(labels['RodmanKit.box_ground_'],0xe6),(0x8014ea44,0xbe)]):
        call(pc,o)
        assert cpu.read(p+0x24)==action
    def save(passed):
        (match/'ticks.json').write_text(json.dumps(dict(rom=rom,start=ready,ticks=rows,passed=passed),indent=2))
    for i in range(36):
        row=frame()
        rows.append(row)
        save(False)
        if i%4==0:native.log(i+1,[(p['action'],p['tick'],p['damage']) for p in row])
        if row[0]['tick']>=21 and row[2]['action']=='0xa':break
    result=[p['damage'] for p in rows[-1]]
    native.log('Damage',result)
    assert result==[0,13,0,3]
    assert rows[-1][0]['tick']>=20 and rows[-1][2]['action']=='0xa'
    save(True)

if __name__=='__main__':run(ROOT/'artifacts/rodman/foundation'/sys.argv[1])
