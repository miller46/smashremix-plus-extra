"""Operate on the saved Jim scene. 'seed' is the explicit from-the-archives import."""
import json
import sys
import os
from pathlib import Path
import bpy

sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[2])]
sys.path.append(str(Path('.venv/Lib/site-packages').resolve()))
from source import ROOT, WORK, BASE, PKG, sha, write
sys.path.append(str(ROOT/'scripts/base_human'))
from scripts.base_human.scene import load, save, export_motion, sample
from scripts.blitz_humanoid.profile import load_profile, read_donor, chain
from scripts.blitz_humanoid.model import build_model
import mesh

scene=PKG/'jim.blend'
assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
mode,version=sys.argv[sys.argv.index('--')+1:]
out=WORK/version
out.mkdir(exist_ok=True,parents=True)
if mode=='special' and (out/'JIM_USP_AIR.bin').exists() and (PKG/'bolt.bin').exists():
    raise RuntimeError('Completed special pass already exists. Use export or select a new version.')
if mode=='seed':
    rig=load(BASE/'motions.blend')
    profile=load_profile(BASE/'profile.json')
    write(PKG/'profile.json',profile)
    mesh.author(rig,profile)
    slots=json.loads((BASE/'bindings.json').read_bytes())
    for slot,b in slots.items():
        a=bpy.data.actions[b['action']]
        a.name=b['action']='JIM_'+slot
    write(PKG/'bindings.json',slots)
    sample(rig,bpy.context.scene,bpy.data.actions['JIM_IDLE'],0)
    save(scene)
profile=load_profile(PKG/'profile.json')
rig=load(scene)
slots=json.loads((PKG/'bindings.json').read_bytes())
if mode not in ('seed','export'):
    import acting
    if mode=='special':
        bpy.data.objects.remove(bpy.data.objects['Jim'],do_unlink=True)
        mesh.author(rig,profile)
    if mode=='special' and not bpy.data.texts.get('Laser triangles'):
        from bolt import import_ray
        import_ray()
    acting.author(mode,profile,rig,slots)
    write(PKG/'bindings.json',slots)
    sample(rig,bpy.context.scene,bpy.data.actions[slots['IDLE']['action']],0)
    rig=save(scene)

_,native,model=read_donor(ROOT/'smashremix/roms/original.z64')
triangles=mesh.collect(profile)
main,body,report=build_model(profile,native,model,triangles)
if (PKG/'colors.json').exists():
    from scripts.jim.wardrobe import pack
    main,body=pack(profile,main,body,report)
assert chain(body,4) and chain(main,0x164)
write(out/'model.json',report)
print('Model',report['triangles'],len(body),flush=True)
anim=PKG/'animations'
anim.mkdir(exist_ok=True)
bindings={}
for slot,b in slots.items():
    action=bpy.data.actions[b['action']]
    if slot.startswith(('USP_', 'DSP_', 'NSP_')) or action.name.startswith('SUIT_'):
        import acting
        info=acting.export(profile,rig,action,slot,b['loop'],out)
    else:
        info=export_motion(rig,action,slot,b['loop'],out)
    bindings[slot]=info
    print(slot, info['duration_ticks'],flush=True)
for slot,b in bindings.items():
    (anim/(slot+'.bin')).write_bytes((out/(b['action']+'.bin')).read_bytes())
(PKG/'main.bin').write_bytes(main)
(PKG/'character.bin').write_bytes(body)
write(PKG/'animation_sources.json',bindings)

if 'NSP_GROUND' in slots:
    from bolt import save_ray
    save_ray()
