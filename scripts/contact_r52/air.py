"""Sample the native forward aerial from a controlled low airborne start."""
from pathlib import Path
import json,runpy,sys,os
ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'artifacts/contact-r52-cpu'
assert __debug__ and os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
for current in (False,True):
    folder=D if current else D/'r51'
    sys.argv=['scenes',str(folder)]
    scene=runpy.run_path(str(ROOT/'scripts/contact_r49/scenes.py'))
    q,run,players,ready,step=scene['pair']('Gengar','Gengar',0,'air')
    for port in (0,2):
        o,p=players[port]
        run(0x800deec8,p)
        assert q.read(p+0x14c)
        root=q.read(o+0x74)
        q.float_at(root+0x1c,ready[port+1]['x']-320)
        q.float_at(root+0x20,ready[port+1]['y']+86)
        q.write(p+0x148,1,1)
        q.write(p+0x1b4,0x8000,2)
        q.write(p+0x1be,0x8000,2)
        q.write(p+0x1c2,60,1)
        q.write(p+0x1c3,0,1)
        run(0x80150b00,o)
        assert q.read(p+0x24)==0xd2,hex(q.read(p+0x24))
    rows=[]
    for t in range(16):
        row=step()
        rows.append(row)
        print(t+1,[(p['action'],p['percent'],round(p['x']),round(p['y'])) for p in row],flush=True)
        if all(x['percent'] for x in row[1::2]):break
    result=dict(rom=scene['info']['rom_sha256'],start=ready,distance=320,height=86,ticks=rows)
    (folder/'candidate/air.json').write_text(json.dumps(result))
