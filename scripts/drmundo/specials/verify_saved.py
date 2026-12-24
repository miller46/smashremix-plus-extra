"""Read-only re-export of the installed actions and held-blade mask."""
from pathlib import Path
import sys,json,os,bpy
from mathutils import Matrix
root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root))
from scripts.blitz_humanoid.profile import load_profile
from scripts.blitz_humanoid.export_animation import export_action
from scripts.blitz_humanoid.rig import runtime_world_matrices

assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
pkg=Path(bpy.data.filepath).parent
manifest=json.loads((pkg/'source-manifest.json').read_bytes())
meta=manifest['specials']
bindings=json.loads((pkg/'animation_sources.json').read_bytes())['bindings']
profile=load_profile(pkg/'profile.json')
rig=bpy.data.objects['HumanoidRig']
obj=bpy.data.objects['DrMundo_Riot_import']
mask=obj.data.attributes['ClassicSourceWeapon']
m=runtime_world_matrices(profile)[12].inverted()@Matrix(profile['authoring_to_runtime']).to_4x4()
blade=[[[round(x) for x in m@obj.data.vertices[i].co] for i in p.vertices]
       for p in obj.data.polygons if mask.data[p.index].value]
assert blade==meta['blade'] and len(blade)==104
assert len(bpy.data.actions)==len(bindings)+1+int('grapple' in manifest) and len(meta['actions'])==8
checks=meta['actions'].copy()
if 'movement' in manifest:
    from scripts.drmundo.movement.core import SLOTS,MIXED,evidence,packed
    ref=evidence(pkg)
    assert set(manifest['movement']['actions'])==set(SLOTS)
    checks.update({s:manifest['animations'][s] for s in SLOTS})
if 'ground' in manifest:
    from scripts.drmundo.ground.casebook import SLOTS as strikes,pack
    assert set(manifest['ground']['actions'])==set(strikes)
    checks.update({s:manifest['animations'][s] for s in strikes})
if 'aerials' in manifest:
    from scripts.drmundo.aerials.ward import SLOTS as air
    assert set(manifest['aerials']['actions'])==set(air)
    checks.update({s:manifest['animations'][s] for s in air})
if 'grapple' in manifest:
    from scripts.drmundo.grapple.carry import attach
    from scripts.drmundo.grapple.clinic import SLOTS as grabs
    checks.update({s:manifest['animations'][s] for s in grabs})
    hold=manifest['grapple']['hold']
    action=bpy.data.actions[hold['action']]
    assert {e.name:e.frame for e in action.pose_markers}==hold['markers']
    data,_=export_action(profile,rig,action,loop=False)
    assert data.hex()==hold['data']
    print('GRAB_HOLD saved inspection source matches',len(data))
for slot,info in checks.items():
    binding=bindings[slot]
    action=bpy.data.actions[binding['action']]
    assert {e.name:e.frame for e in action.pose_markers}==info['markers']
    data,_=export_action(profile,rig,action,loop=binding['loop'])
    if 'movement' in manifest and slot in MIXED:
        assert data.hex()==manifest['air_body_animation_hex'][slot]
        data=packed(slot,data,ref)
    if slot=='DASH_ATTACK':
        assert data.hex()==manifest['dash_body_animation_hex']
        data=pack(data,manifest)
    if 'grapple' in manifest and slot in manifest['grapple']['bodies']:
        assert data.hex()==manifest['grapple']['bodies'][slot]
        data=attach(slot,data)
    assert data==(pkg/'animations'/(slot+'.bin')).read_bytes(),slot
    print(slot,'saved source matches',len(data))
