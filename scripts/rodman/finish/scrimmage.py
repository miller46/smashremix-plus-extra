"""Start actual four-player Dream Land logic, stopping at the first release. No graphics."""
from pathlib import Path
import json,os,sys
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts')]
from scripts.check_throw_pair import prepare,log

def run(out,opponent=8):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1' and __debug__
    meta=json.loads((out/'build.json').read_bytes())
    match=out/f'scrimmage-{opponent}'
    match.mkdir()
    os.link(out/meta['rom'],match/'ssb64asm_extra.z64')
    os.link(out/'logfile.log',match/'symbols.log')
    (match/'build.json').write_text(json.dumps(dict(meta,packages={'RODMAN':meta['id']})))
    cpu,call,players,rom=prepare(match,'Rodman',opponent,120,1)
    (actor,fp),(other,victim)=players[:2]
    rows=[]
    def step():
        call(0x8000A5E4)
        assert all(cpu.read(o+0x84)==p for o,p in players)
        row=[dict(action=hex(cpu.read(p+0x24)),damage=cpu.read(p+0x2c),
                  x=cpu.float_at(cpu.read(o+0x74)+0x1c),grab=cpu.read(p+0x840),
                  held=cpu.read(p+0x844)) for o,p in players]
        rows.append(row)
        (match/'ticks.json').write_text(json.dumps(rows,indent=2))
        return row
    for i in range(30):
        row=step()
        if i>=2 and all(z['action']=='0xa' for z in row[:2]):break
    else:raise ValueError(row)
    for obj,owner in players:call(0x800e7f68,obj)
    call(0x80149ba8,actor)
    assert cpu.read(fp+0x24)==0xa6
    for i in range(32):
        a,b=step()[:2]
        if a['action']=='0xa8' and b['action']=='0xac':break
        assert a['action']!='0xa',('miss',i,a,b)
    assert cpu.read(fp+0x840)==other and cpu.read(victim+0x844)==actor
    log('hold',i,a,b)
    cpu.write(0x80045230,80,1)
    for i in range(32):
        a,b=step()[:2]
        cpu.write(0x80045230,0,1)
        if b['damage']==8 and a['grab']==0 and b['held']==0:break
    else:raise ValueError(('no clean release',a,b))
    assert all(p['damage']==0 for p in rows[-1][::2]+rows[-1][3:])
    log('release',i,a,b)
    (match/'result.json').write_text(json.dumps(dict(rom=rom,opponent=opponent,frames=len(rows),last=rows[-1])))
if __name__=='__main__':run(ROOT/'artifacts/rodman/foundation'/sys.argv[1])
