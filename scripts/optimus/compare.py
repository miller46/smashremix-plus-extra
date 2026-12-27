"""Compare recovery and both throws against the last supplied build with identical inputs."""
from pathlib import Path
import hashlib
import inspect
import json
import os
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT/'scripts'), str(ROOT/'tests')]
from tests.blitz_mips import Mips, symbols
from tests.test_css_preview_runtime import CssRom
import check_throw_pair as native

HOME = ROOT/'artifacts/optimus'
O, P, A, TOP = 0x81000000, 0x81001000, 0x81003000, 0x81004000


def read(path):
    return json.loads(path.read_bytes())


def save(path, data):
    path.write_text(json.dumps(data, indent=2)+'\n')


def arcs(folder):
    receipt = read(folder/'build.json')
    labels = symbols(folder/'symbols.log')
    rom = CssRom(folder/'ssb64asm_extra.z64')
    assert hashlib.sha256(rom.data).hexdigest() == receipt['rom_sha256']
    base = labels['Character.OPTIMUS_character_struct']
    attrs = rom.word(base+0x60)
    main = (folder/'main.bin').read_bytes()
    row = labels['Character.OPTIMUS_action_array']+20*(0xeb-0xdc)
    fighter = rom.fighter_id(base)
    entry = rom.word(labels['Character.air_usp.table'] + fighter*4)
    assert entry == labels['Prime.up_']

    def probe(facing, stick, drop):
        q = Mips(rom)
        q.map(O, bytes(0x10000))
        q.map(A, main[attrs:])
        for a,v in ((O+0x84,P),(O+0x74,TOP),(P+4,O),(P+8,fighter),(P+0x44,facing),
                    (P+0x9c8,A),(P+0x14c,1),(P+0x24,26),(P+0x8e8,TOP)):
            q.write(a,v)
        q.write(P+0x148,1,1)
        q.write(P+0x1c2,stick*facing,1)
        q.write(P+0x1c3,55 if stick else 80,1)
        q.float_at(P+0x4c,drop)
        q.traps[0x800e6f24] = lambda c:c.write(P+0x24,c.r[5])
        q.traps[0x801438f0] = lambda c:c.write(P+0x24,58)
        q.run(entry,a0=O)
        assert q.read(P+0x24)==0xeb
        x = y = 0.
        points = []
        for t in range(1,35):
            q.float_at(O+0x78,t)
            q.run(rom.word(row+4),a0=O)
            if t==34:
                assert q.read(P+0x24)==58 and q.read(P+0x148,1)==2
                break
            q.run(rom.word(row+12),a0=O)
            dx,dy = q.float_at(P+0x48)*facing,q.float_at(P+0x4c)
            x += dx
            y += dy
            points.append([round(x,2),round(y,2)])
        assert points[6][1]>points[5][1] and points[5][1]<0
        return dict(path=points,at_exit=points[-1],highest=max(p[1] for p in points))

    result = {}
    for name,stick,drop in [('vertical',0,0),('falling',0,-30),('diagonal',55,-30)]:
        result[name]=probe(1,stick,drop)
        assert result[name]==probe(-1,stick,drop)
    return result


def throws(folder, log):
    """Two pairs launch Mario away from center on the same Dream Land clock."""
    src = inspect.getsource(native.prepare)
    src = src.replace('own, opponent, 0, 8','own, opponent, own, opponent')
    src = src.replace('(-200, -200 + separation * facing, -1500, 1500)',
                      '(400, 400 + separation, -700, -700 + separation)')
    env = dict(vars(native))
    exec(src,env)
    q,run,players,digest = env['prepare'](folder,'Optimus',0,300,1)
    assert [q.read(p+8) for _,p in players[1::2]]==[0,0]
    samples = []
    def step():
        run(0x8000a5e4)
        state = [dict(action=q.read(p+0x24),pct=q.read(p+0x2c),
                      x=round(q.float_at(q.read(o+0x74)+0x1c),2),
                      y=round(q.float_at(q.read(o+0x74)+0x20),2),
                      clock=q.float_at(o+0x78)) for o,p in players]
        samples.append(state)
        save(log,dict(rom=digest,frames=samples))
        if len(samples)%10 == 0:
            print('throw',folder.parent.name,len(samples),[(hex(r['action']), r['pct'], r['x']) for r in state],flush=True)
        return state
    for t in range(25):
        frame=step()
        if t>=2 and all(r['action']==10 for r in frame):break
    else:raise AssertionError(frame)
    for o,p in players:run(0x800e7f68,o)
    for o,p in players[::2]:run(0x80149ba8,o)
    assisted=[]
    for t in range(40):
        frame=step()
        # This is a distance test. If the search misses at the fixed spacing,
        # explicitly pair the actors on the last search tick and flag the setup.
        if t==8:
            for i in (0,2):
                o,p=players[i]
                victim,target=players[i+1]
                if frame[i]['action']==0xa6 and frame[i+1]['action']==10:
                    assert q.read(p+0x294) and not q.read(p+0x840)
                    capture=q.read(p+0x83c)
                    q.write(p+0x830,victim)
                    run(0x80149f04,o)
                    run(capture,victim,o)
                    assert q.read(target+0x844)==o
                    assisted.append(i+1)
                    print('paired directly at tick 9 for distance check',i+1,flush=True)
        if [r['action'] for r in frame]==[0xa8,0xac,0xa8,0xac]:break
        if any(r['action']==10 for r in frame[::2]):raise AssertionError(('miss',frame))
    else:raise AssertionError(('hold',frame))
    for i in (0,2):
        assert q.read(players[i][1]+0x840)==players[i+1][0]
        q.write(0x80045230+10*i,80 if i==0 else -80,1)
    frame=step()
    for i in (0,2):q.write(0x80045230+10*i,0,1)
    assert [r['action'] for r in frame[::2]]==[169,170],frame
    release={}
    for t in range(1,45):
        frame=step()
        for i in (1,3):
            if frame[i]['pct'] and i not in release:release[i]=len(samples)-1
        if len(release)==2 and len(samples)>max(release.values())+16:break
    assert [r['pct'] for r in frame]==[0,10,0,12],frame
    assert all(not q.read(p+off) for _,p in players for off in (0x840,0x844))
    result=dict(rom=digest,frames=samples,assisted_ports=assisted,setup='outward')
    for i,key,sign in [(1,'forward',1),(3,'back',-1)]:
        start=release[i]
        dx=sign*(samples[start+16][i]['x']-samples[start][i]['x'])
        assert dx>0
        result[key]=dict(release=start,dx16=round(dx,2))
    return result


def compare(out):
    assert os.getenv('BLITZ_HEAVY_LOCK_HELD')=='1'
    before=HOME/'P03/candidate'
    after=out/'candidate'
    aa,bb=arcs(before),arcs(after)
    for name in aa:
        print(name,'rise',aa[name]['highest'],bb[name]['highest'],flush=True)
        assert bb[name]['highest']>aa[name]['highest']
    recovery=dict(before=aa,after=bb,scope='Native air physics to tick 33, before special fall. No map or ledge check.')
    save(after/'recovery.json',recovery)
    if (out/'index.html').exists() and not (out/'changes.gif').exists():
        from duel import publish
        publish(out,recovery)
    saved={}
    for label,folder in [('before',before),('after',after)]:
        path=after/('outward-'+label+'.json')
        trace=read(path) if path.exists() else throws(folder,after/('samples-'+label+'.json'))
        assert trace['setup']=='outward'
        assert trace['rom']==read(folder/'build.json')['rom_sha256']
        save(path,trace)
        saved[label]={k:trace[k] for k in ('rom','forward','back','assisted_ports')}
        print(label,saved[label],flush=True)
    for direction in ('forward','back'):
        assert saved['after'][direction]['release']==saved['before'][direction]['release']
        assert saved['after'][direction]['dx16']>saved['before'][direction]['dx16']
    assert saved['after']['assisted_ports']==saved['before']['assisted_ports']
    save(after/'throws-distance.json',saved)


if __name__=='__main__':
    compare(HOME/sys.argv[1])
