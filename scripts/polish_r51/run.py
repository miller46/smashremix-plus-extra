"""Apply the R51 overlays to the complete, pinned R50 roster in a private directory."""
import sys, os, shutil, subprocess, time, runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'roster_r50'))
import rebuild
from builder import b, ROOT, A, ROM, read, write, digest
m = rebuild.build
D = b.DEST = m.DEST = A/'polish-r51'
W = m.W = b.W = D/'workspace'
C = m.OUT = b.OUT = D/'candidate'
NAME = m.RELEASE = b.RELEASE = 'EXTRA35-20261225R51-POLISH-SRAM96.z64'
E = W/'extra_characters'
PREV = A/'roster-r50/candidate'


def export():
    from moves import changes
    assert (W/'roster-r50.ready').read_text()=='35'
    base = D/'baseline'
    if not base.exists():
        base.mkdir()
        shutil.copyfile(C/'sources.json',base/'sources.json')
    inputs = read(base/'sources.json')
    def old(name, rel):
        p = base/name/rel
        if not p.exists():
            p.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(E/name/rel,p)
        assert digest(p)==inputs[name][rel]
        return p.read_bytes()
    changed = {}
    for name,rel,data in changes(old):
        p = E/name/rel
        if rel in inputs[name]:
            assert old(name,rel)!=data, (name,rel)
        m.fresh(p,data)
        inputs[name][rel] = digest(p)
        changed.setdefault(name,{})[rel]=digest(p)
    print({n:len(items) for n,items in changed.items()})
    write(C/'sources.json',inputs)
    write(C/'changed.json',changed)


def main(entry=__file__, before_assemble=None):
    b.lease()
    task,*keys = sys.argv[1:]
    if task in ('stage','build','append','install','assemble'):
        m.OLD = D/'overrides'
        m.configure()
        b.stage = rebuild.stage
        if task=='stage':
            m.prepare()
            return
        if task=='build':
            export()
        if task in ('build','append'):
            b.append()
        if task!='assemble':
            m.install()
        if before_assemble:
            before_assemble(W)
        b.assemble()
    elif task=='export':
        export()
    elif task=='review':
        from review import render,reactions,punches
        render(E,D)
        reactions(E,D)
        punches(E,D)
    elif task=='suite':
        sha = read(C/'build.json')['rom_sha256']
        failures=[]
        previous=read(PREV/'qualification.json')
        for key in keys or (previous['gates']+previous['incoming_tests']+['polish','motion','recovery','jab']):
            path=C/(key+'.ok')
            if path.exists() and path.read_text()==sha: continue
            print(time.ctime(),key,flush=True)
            with (D/(key+'-test.log')).open('ab') as out:
                ret=subprocess.run([sys.executable,'-B','-u',entry,'check',key],cwd=ROOT,stdout=out,stderr=subprocess.STDOUT)
            if ret.returncode or not path.exists() or path.read_text()!=sha:
                failures.append(key)
                print('FAILED',key,flush=True)
        if failures: raise SystemExit(str(failures))
    elif task=='check':
        from qualify import check
        check(keys[0])
    else:
        raise ValueError(task)

if __name__=='__main__':
    main()
