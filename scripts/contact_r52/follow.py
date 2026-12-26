"""Probe the largest remaining spacing flags with the actual Dream Land actors."""
import json,os,runpy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'artifacts/contact-r52-cpu'
assert __debug__ and os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
sys.argv=['scenes',str(D)]
scene=runpy.run_path(str(ROOT/'scripts/contact_r49/scenes.py'))
for test,one,two,last in [('grab','Achilles','Mises',0),('chain','DKUlt','DKUlt',8)]:
    q,run,players,ready,step=scene['pair'](one,two,0,test,last)
    assert ready[1]['kind']==0 and ready[3]['kind']==last
    catch=test=='grab'
    for o,p in players[::2]:
        run(0x80149ba8 if catch else 0x8014ea44,o)
        assert q.read(p+0x24)==(0xa6 if catch else 0xbe)
    rows=[]
    linked=[False,False]
    for tick in range(1,17 if catch else 35):
        if not catch:
            for o,p in players[::2]:
                if q.read(p+0x24)==0xbe:
                    # Buffer the second A. Leave its start and movement to the native jab callback.
                    q.write(p+0xb18,1)
        s=step()
        rows.append(s)
        print(test,tick,[(v['action'],v['percent'],round(v['x'])) for v in s],flush=True)
        if catch:
            for j in (0,2):
                if s[j]['catch']==players[j+1][0] and s[j+1]['held']==players[j][0]:
                    linked[j//2]=True
            if all(linked):break
        elif all(len({r[j]['percent'] for r in rows})>=3 for j in (1,3)):break
    record=dict(rom=scene['info']['rom_sha256'],fighters=[one,two],start=ready,ticks=rows)
    if catch:record['linked']=linked
    else:
        record['second']=[any(r[j]['action']=='0xbf' for r in rows) for j in (0,2)]
        record['damage']=[sorted({r[j]['percent'] for r in rows}) for j in (1,3)]
    (D/'candidate'/('follow-'+test+'.json')).write_text(json.dumps(record))
