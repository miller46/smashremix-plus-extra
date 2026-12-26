"""Run each R50 gate in its own interpreter and layer on R51 checks."""
import importlib.util
import os, sys, runpy
from pathlib import Path
from builder import ROOT, HERE, DEST, OUT, W, ROM, read, write, digest, inventory
import builder as m


def sources():
    inputs=read(OUT/'sources.json')
    return {k:(DEST/'matched'/k,v) for k,v in inputs.items()}


def matched(name):
    path,files=sources()[name]
    old=m.A/'contact-r49/final/matched'/name
    for rel,sha in files.items():
        target=path/rel
        if target.is_file():continue
        target.parent.mkdir(exist_ok=True,parents=True)
        for src in [W/'extra_characters'/name/rel,old/rel,ROOT/'roster/r50'/name/rel,ROOT/'extra_characters'/name/rel]:
            if src.is_file() and digest(src)==sha:
                os.link(src,target)
                break
        else:
            raise ValueError(str(target))
    assert inventory(path)==files


def check(key):
    if key in ('blitz','gyarados','rodman','mises','zangief'):
        sys.argv=['fighters',key]
        runpy.run_path(str(HERE/'fighters.py'),run_name='__main__')
        return
    if key in ('polish','motion','recovery','jab'):
        import probes
        sha=read(OUT/'build.json')['rom_sha256']
        assert sha==digest(OUT/ROM)
        write(OUT/(key+'.json'),dict(rom=sha,results=getattr(probes,key)()))
        (OUT/(key+'.ok')).write_text(sha)
        return
    for n in {'mundo':['DrMundo'],'release':['Achilles','DrMundo'],'ring':['Scorpion','SubZero']}.get(key,[]):
        matched(n)
    m.OLD=DEST
    m.sources=sources
    # Keep "check" free for each fighter's own check.py.
    spec=importlib.util.spec_from_file_location('r50checks',HERE/'check.py')
    parent=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(parent)
    if key=='payloads':
        parent.checks.REVISIONS.update({k:'R51' for k in read(OUT/'changed.json')})
    if key=='heap':
        # Only the two kick-speed expectations differ from the pinned suite.
        # Load the frozen fixture with those constants changed in memory.
        before=parent.checks.child
        def child(label,cmd,cwd):
            if label=='bomberman-callbacks':
                entry=Path(__file__).with_name('bomb.py')
                cmd=[entry,*cmd]
            return before(label,cmd,cwd)
        parent.checks.child=child
    parent.check(key)
