"""Use the four-player Dream Land fixture for two simultaneous jab sequences."""
import inspect,math
from scripts.clippy.roster import ROOT,read,write
from tests.blitz_mips import signed
import check_throw_pair as native


def play(out):
    info=read(out/'build.json')
    path=ROOT/'scripts/contact_r49/scenes.py'
    src=path.read_text()
    body=src[src.index('def pair('):src.index('def scene(')]
    env=dict(globals(),info=info,OUT=out)
    exec(compile(body,str(path),'exec'),env)
    q,run,players,ready,step=env['pair']('Clippy','Clippy',0,'jab')
    kind=int(info['packages']['CLIPPY'],16)
    assert [x['kind'] for x in ready]==[kind,0,kind,8]
    for o,p in players[::2]:
        run(0x8014ea44,o)
        assert q.read(p+0x24)==0xbe
    rows=[]
    for tick in range(1,46):
        row=step()
        rows.append(row)
        print(tick,[(x['action'],x['percent'],round(x['x'])) for x in row],flush=True)
        if tick>=10 and all(x['action']=='0xa' for x in row[::2]):break
    write(out/'clippy-jabs.json',rows)
    damage=[max(r[i]['percent'] for r in rows) for i in range(4)]
    assert all(x['action']=='0xa' for x in rows[-1][::2])
    assert damage==[0,3,0,3],damage
    return dict(passed=True,rom=info['rom_sha256'],ticks=tick,ready=ready,damage=damage)
