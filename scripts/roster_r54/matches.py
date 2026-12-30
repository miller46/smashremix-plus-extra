"""Run the incoming fighters on the compiled four-port Dream Land fixture."""
import os
import runpy
import sys

from release import C, D, E, ROOT, ROM, read, write


def mixed(sha,ids):
    sys.argv = ['scenes',str(D)]
    scene = runpy.run_path(str(ROOT/'scripts/contact_r49/scenes.py'))
    order = ['Hulk','Cartman','Optimus','EarthwormJim']
    q,run,players,ready,step = scene['pair'](order[0],order[2],ids[order[1]],'jab',ids[order[3]])
    assert [r['kind'] for r in ready] == [ids[n] for n in order]
    for actor,fp in players[::2]:
        run(0x8014ea44,actor)
        assert q.read(fp+0x24) == 0xbe
    rows = []
    for tick in range(50):
        row = step()
        rows.append(row)
        print(tick,[(v['action'],v['percent']) for v in row],flush=True)
        if tick>10 and all(v['action']=='0xa' for v in row[::2]):
            break
    assert all(v['action']=='0xa' and not v['percent'] for v in row[::2])
    assert all(v['percent']>0 for v in row[1::2])
    return dict(rom=sha,passed=True,order=order,start=ready,rows=rows)


def link(src,dst):
    dst.parent.mkdir(parents=True,exist_ok=True)
    if not dst.exists():
        os.link(src,dst)
    assert dst.samefile(src)


def play(name,meta,ids):
    sha = meta['rom_sha256']
    if name == 'mixed':
        return mixed(sha,ids)
    out = D/'matches'/name
    dest = out/'candidate'
    link(C/ROM,dest/ROM)
    link(C/'symbols.log',dest/'symbols.log')
    if name == 'Optimus':
        from scripts.optimus.scene_test import scene
        link(C/'build.json',dest/'build.json')
        link(E/name/'displays.json',out/'fighters/Optimus/displays.json')
        scene(out)
        return read(dest/'drive.json')
    # Give the standalone harness the same cartridge and symbols, with
    # its own scoped receipt format and the ID from the full build.
    link(C/'symbols.log',dest/'logfile.log')
    write(dest/'build.json',dict(rom=ROM,sha256=sha,symbols=meta['symbols_sha256'],
                                 id=meta['packages'][name.upper()]))
    package = {'Hulk':'hulk','Cartman':'cartman','EarthwormJim':'jim'}[name]
    sys.path.insert(0,str(ROOT/'scripts'/package))
    from battle import run_match
    run_match(out)
    result = read(dest/'battle.json')
    assert result['sha256'] == sha
    return dict(rom=sha,passed=True,id=ids[name],battle=result)
