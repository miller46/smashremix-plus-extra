"""Bake captor clips plus the retained-pose performance and native carry angles."""
from clinic import *
from scripts.drmundo.specials.build import run
d=dest()
if 'seal' not in sys.argv:
    run(d,'author',[str(BLENDER),'--background','--threads','2','--factory-startup',
        str(SRC/'drmundo.blend'),'--python-exit-code','1','--python',
        str(HERE.parent/'ground/author.py'),'--','--grapple',str(d)],ROOT)
meta=read(d/'draft.json')
bind=read(d/'binding.json')
from scripts.drmundo.grapple.carry import install
install(meta,bind,d.name)
save(PKG/'animation_sources.json',bind)
meta['blend_sha256']=digest(PKG/'drmundo.blend')
meta['files']={k:v for k,v in files(PKG).items() if k!='source-manifest.json'}
save(PKG/'source-manifest.json',meta)
