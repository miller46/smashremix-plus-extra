"""Read-only re-export of the eight saved actions and held-blade mask."""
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
meta=json.loads((pkg/'source-manifest.json').read_bytes())['specials']
bindings=json.loads((pkg/'animation_sources.json').read_bytes())['bindings']
profile=load_profile(pkg/'profile.json')
rig=bpy.data.objects['HumanoidRig']
obj=bpy.data.objects['DrMundo_Riot_import']
mask=obj.data.attributes['ClassicSourceWeapon']
m=runtime_world_matrices(profile)[12].inverted()@Matrix(profile['authoring_to_runtime']).to_4x4()
blade=[[[round(x) for x in m@obj.data.vertices[i].co] for i in p.vertices]
       for p in obj.data.polygons if mask.data[p.index].value]
assert blade==meta['blade'] and len(blade)==104
assert len(bpy.data.actions)==61 and len(meta['actions'])==8
for slot,info in meta['actions'].items():
    binding=bindings[slot]
    action=bpy.data.actions[binding['action']]
    assert {e.name:e.frame for e in action.pose_markers}==info['markers']
    data,_=export_action(profile,rig,action,loop=binding['loop'])
    assert data==(pkg/'animations'/(slot+'.bin')).read_bytes(),slot
    print(slot,'saved source matches',len(data))
