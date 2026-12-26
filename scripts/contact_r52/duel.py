"""Run point-blank A and grab actions in two pairs on Dream Land."""
from pathlib import Path
import sys,os,json,runpy

ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'artifacts/contact-r52-cpu'
assert __debug__ and os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
revision,*keys=sys.argv[1:]
assert revision in ('r51','r52')
folder=D/'r51' if revision=='r51' else D
sys.argv=['scenes',str(folder)]
scene=runpy.run_path(str(ROOT/'scripts/contact_r49/scenes.py'))
pairs={
    'size':('Core','Tall',0),
    'short':('Stout','Zangief',8),
    'open':('Blitz','Mises',8),
    'hold':('Gengar','Tall',0),
    'lift':('Blitz','Mises',8),
}
for key in keys or pairs:
    one,two,victim=pairs[key]
    q,run,players,ready,step=scene['pair'](one,two,victim,key)
    pc,action={ 'hold':(0x80149ba8,0xa6), 'lift':(0x801505f0,0xcf) }.get(key,(0x8014ea44,0xbe))
    for o,p in players[::2]:
        run(pc,o)
        assert q.read(p+0x24)==action
    ticks=[]
    for i in range(26 if key=='lift' else 16):
        s=step()
        ticks.append(s)
        def success(j):
            if key=='hold':return s[j]['catch']==players[j+1][0] and s[j+1]['held']==players[j][0]
            return s[j+1]['percent']>0
        if all(success(j) for j in (0,2)):break
    result=[success(j) for j in (0,2)]
    print(key,one,two,result,[p['percent'] for p in s],flush=True)
    (folder/'candidate'/('pair-'+key+'.json')).write_text(json.dumps(dict(
        rom=scene['info']['rom_sha256'],fighters=[one,two],start=ready,ticks=ticks,connected=result)))
