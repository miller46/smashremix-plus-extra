"""M07 editable source and matched clips in the isolated M06 workspace."""
from ward import *
from scripts.drmundo.specials.build import run
d=dest()
if 'seal' not in sys.argv:
    run(d,'author',[str(BLENDER),'--background','--threads','2','--factory-startup',
        str(SRC/'drmundo.blend'),'--python-exit-code','1','--python',
        str(HERE.parent/'ground/author.py'),'--','--aerials',str(d)],ROOT)
meta=read(d/'draft.json')
bind=read(d/'binding.json')
if 'final' in sys.argv:
    from cues import install
    install(meta)
    # GrabWait uses +9DC for input. Putting the same handler at +9D8
    # re-enters throw selection inside the engine's status exit path.
    path=PKG/'DrMundoGrabs.asm'
    old=(SRC/path.name).read_bytes()
    store=b'sw t0,0x9D8(a0)'
    assert old.count(store)==1
    path.write_bytes(old.replace(store,b'sw t0,0x9DC(a0) // GrabWait input, never status exit'))
    meta['grab_runtime_identity']['artifact_sha256']=digest(path)
    meta['aerials']['version']=d.name
bind['gameplay']['custom_action_overrides']['smashes/aerials/landings']=(
    'Five butcher chops, rising heave, front and back slam. Optional charge. '
    'Five air strikes, five dedicated landings, retained aerial and Z-cancel timing.')
save(PKG/'animation_sources.json',bind)
meta['blend_sha256']=digest(PKG/'drmundo.blend')
meta['files']={k:v for k,v in files(PKG).items() if k!='source-manifest.json'}
save(PKG/'source-manifest.json',meta)
