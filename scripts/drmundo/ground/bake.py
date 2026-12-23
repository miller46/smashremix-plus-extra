"""Reopen the scene and review the matched movement in the isolated workspace."""
from casebook import *
from scripts.drmundo.specials.build import run
d=dest()
if 'seal' not in sys.argv:
    run(d,'author',[str(BLENDER),'--background','--threads','2','--factory-startup',
        str(SRC/'drmundo.blend'),'--python-exit-code','1','--python',str(HERE/'author.py'),'--',str(d)],ROOT)
meta=read(d/'draft.json')
bind=read(d/'binding.json')
from commands import moves
moves(meta)
bind['gameplay']['mode']='67 owned clips and 159 retained resources. Manual match review pending.'
bind['gameplay']['custom_action_overrides'].update({
    'A jabs/tilts':'Left palm to cleaver on 14. Five aimed checks, overhead hook, low sweep back to crouch.',
    'smashes/aerials/landings':'Five butcher chops, rising heave and two-sided slam with a late backhand. Optional charge. Existing aerials and landings.',
    'Dash Attack':'Shoulder and braced steel on 9 to 16. Original native carry and callbacks.'})
save(PKG/'animation_sources.json',bind)
meta['blend_sha256']=digest(PKG/'drmundo.blend')
meta['files']={k:v for k,v in files(PKG).items() if k!='source-manifest.json'}
save(PKG/'source-manifest.json',meta)
