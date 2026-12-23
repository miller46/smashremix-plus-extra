"""Author and seal a complete movement pass in a private M04 workspace."""
from core import *
from scripts.drmundo.specials.build import run
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
dest=OUT/sys.argv[1]
dest.mkdir(exist_ok=True)
if 'seal' not in sys.argv:
    run(dest,'author',[str(BLENDER),'--background','--threads','2','--factory-startup',
        str(SRC/'drmundo.blend'),'--python-exit-code','1','--python',str(HERE/'author.py'),'--',str(dest)],ROOT)
source=read(dest/'draft.json')
bind=read(dest/'binding.json')
bind['gameplay']['mode']='63 owned clips and 159 retained resources. Manual match review pending.'
bind['gameplay']['custom_action_overrides'].update({
    'Idle':'144 ticks. Two breaths, glance at the cleaver, lagging wrist.',
    'Major ground movement':'Original walks, staggered run, turning and braking, three crouch actions. Keep native movement and events.',
    'Major air movement':'Shared jump squat, four jumps, two falling loops, light and heavy landing. Preserve hidden root programs.',
    'Up B ground/air':'Code Purple. Chest thump, steerable launch on 7, rising hit 8 through 17, 32-tick scrambling fall and heavy landing.'})
save(PKG/'animation_sources.json',bind)
extra=['','// Crouch entry, breathing hold and release retain their native commands.']
for slot in CROUCH:
    extra.append('Character.edit_action_parameters(DRMUNDO,0x%02X,File.DRMUNDO_ANIM_%s,-1,0x00000001)'%(SLOTS[slot][0],slot))
(PKG/'motions_data.asm').write_text((SRC/'motions_data.asm').read_text()+'\n'.join(extra)+'\n',newline='\n')
source['movement']=dict(version='M05',actions=SLOTS,base_manifest=digest(SRC/'source-manifest.json'),
    provenance='Current movement keys supersede historical motion_authoring, air_authoring and recovery pose reports.')
source['blend_sha256']=digest(PKG/'drmundo.blend')
source['files']={k:v for k,v in files(PKG).items() if k!='source-manifest.json'}
save(PKG/'source-manifest.json',source)
print('Matched package',len(source['files'])+1)
