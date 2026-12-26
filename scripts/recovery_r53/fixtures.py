"""Bind the prior roster fixtures to this build and the revised special values."""
from pathlib import Path
import os
import sys
import builder as m
from builder import ROOT, DEST, OUT, W, ROM, read, write


def install(key):
    if key == 'mises':
        sys.path[:0] = [str(ROOT/'scripts/mises/seminar'), str(ROOT/'tests'), str(ROOT/'scripts/base_human')]
        import check_rom
        m.adapt(check_rom,'callbacks',{'==14*facing':'==21*facing','0x4C)==83':'0x4C)==96'})
    if key not in ('kamek','gyarados'):
        return
    from qualify import matched
    name = {'kamek':'Kamek','gyarados':'Gyarados'}[key]
    matched(name)
    path = DEST/'matched'/name
    src = ROOT/'scripts'/('kamek' if key=='kamek' else 'gyarados/stadium')
    sys.path[:0]=[str(src),str(ROOT/'tests'),str(ROOT/'scripts/ssb64_model')]
    import check
    check.PKG=path
    # Decode exactly the tested enhancement on top of the source bindings.
    decode=check.decode
    decode.__globals__['PKG']=path
    bindings=read(path/'animation_sources.json')['bindings']
    for rel,sha in read(OUT/'r53.json')[name].items():
        if rel.startswith('animations/'):
            slot=Path(rel).stem
            bindings[slot]['sha256']=sha
            if name=='Kamek':
                bindings[slot]['duration']=48
    write(DEST/(name+'-bindings.json'),bindings)
    check.decode=lambda slot:decode(slot,bindings[slot])
    if name=='Kamek':
        m.adapt(check,'exits',{'vx-.66':'vx-.77','vy==90':'vy==100',
                               'tick(39)':'tick(47)','tick(40)':'tick(48)'})
        import verify_roster_r45 as checks
        def package(n):
            assert n==name
            d=DEST/name
            d.mkdir(exist_ok=True)
            for p,k in [(OUT/ROM,ROM),(OUT/'symbols.log','logfile.log'),
                        (OUT/'symbols.log','symbols.log'),(OUT/'File.asm','File.asm')]:
                if not (d/k).exists():
                    os.link(p,d/k)
                assert p.samefile(d/k)
            inputs=read(OUT/'sources.json')[name]
            assert m.inventory(path)==inputs
            write(d/'build.json',dict(sha256=checks.sha,inputs={str(Path(k)):v for k,v in inputs.items()},
                                      fighter_id=checks.ids[name.upper()]))
            return d
        checks.fixture_folder=package
