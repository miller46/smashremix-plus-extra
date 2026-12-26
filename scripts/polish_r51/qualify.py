"""Run each R50 gate in its own interpreter and layer on R51 checks."""
import importlib.util
import os, sys, runpy, tempfile, zipfile, shutil, json, hashlib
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


def cu_payloads():
    """Reproduce the R37 and R51 actor from the same source, varying only the HUD."""
    from smashremix_extra.character import hud_icons as h
    pkg=W/'extra_characters/CuChulainn'
    icons=h.HudIcons((pkg/'main.bin').read_bytes(),0x164,0,
                     (pkg/'main_reqlist.txt').read_text().splitlines(True))
    assert icons.ok and len(icons.luts)==6
    for emblem in (False,True):
        data=bytearray((pkg/'character.bin').read_bytes())
        if emblem:
            h.replace_emblem(icons,data,4,pkg/'hud.png')
        palettes=h.replace_stock_icon(icons,data,4,h.stock_icon_paths(str(pkg),6))
        h.build_palette_array(icons,data,4,6,palettes)
        yield hashlib.sha256(data).hexdigest()


def castle_child(before,label,cmd,cwd=ROOT):
    capture=m.A/'cu-r37/candidate'
    script=cmd[0]
    source=script.read_text(encoding='utf-8')
    root="args.base.parent/'workspace'"
    test="if k not in ('bomb.bin','sprites.bin'):"
    assert source.count(root)==source.count(test)==1
    old,new=cu_payloads()
    source=source.replace(root,f'Path({str(capture.parent/"workspace")!r})')
    source=source.replace(test,f"""if k=='Cú':
                need(sha256(old[k]).hexdigest()=='{old}', 'Original actor mismatch')
                need(sha256(new[k]).hexdigest()=='{new}', 'Unexpected change outside emblem')
                report['checks']['emblem']=['{old}','{new}']
            elif k not in ('bomb.bin','sprites.bin'):""")
    script.write_text(source,encoding='utf-8')
    if (capture/ROM).exists():
        return before(label,cmd,cwd)
    # Rejoin the archived R37 ROM with its original symbols and IDs privately.
    archive=m.A/'cleanup-r50-20261225'
    assert (archive/'early-rosters.verified').exists()
    unpack=runpy.run_path(str(archive/'restore.py'))['unpack']
    with tempfile.TemporaryDirectory(dir=DEST) as tmp:
        ref=Path(tmp)
        with zipfile.ZipFile(archive/'early-rosters.zip') as z, (ref/ROM).open('xb') as f:
            unpack(z,json.loads(z.read('index.json')),(capture/ROM).relative_to(ROOT).as_posix(),f)
        for name in ('symbols.log','File.asm'):
            shutil.copyfile(capture/name,ref/name)
        return before(label,[*cmd,'--base',ref],cwd)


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
    if key=='castle':
        from functools import partial
        parent.checks.child=partial(castle_child,parent.checks.child)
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
