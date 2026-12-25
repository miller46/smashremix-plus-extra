"""Reopen the saved foundation and generate the matched game resources in a fresh folder."""
import hashlib
import json
import os
from pathlib import Path
import sys
import bpy
from mathutils import Vector, Matrix

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from scripts.rodman.foundation import fit, stance
from scripts.rodman.author_visual_study import rig_record, apply_action
from scripts.rodman.signature_data import basketball_bytes,move_data
from scripts.rodman.kit_data import KIT
from scripts.blitz_humanoid.profile import load_profile
from scripts.blitz_humanoid.export_model import export_model,collect_material
from scripts.blitz_humanoid.export_animation import export_action
from scripts.humanoid.neutral_special import append_bullet_dependency

BASE=ROOT/'extra_characters/Rodman'
def read(path):return json.loads(path.read_bytes())
def save(path,value):path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf8',newline='\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def ball_data(profile):
    mesh=bpy.data.objects['Rodman_basketball'].data
    matrix=Matrix(profile['authoring_to_runtime']).to_4x4()
    pts=[matrix@v.co for v in mesh.vertices]
    midpoint=Vector(tuple((min(v[i] for v in pts)+max(v[i] for v in pts))/2 for i in range(3)))
    tris=[[(tuple(round(x) for x in pts[i]-midpoint),tuple(mesh.uv_layers.active.data[j].uv))
            for i,j in zip(p.vertices,p.loop_indices)] for p in mesh.polygons]
    tex=collect_material(mesh.materials[0])['texture']
    return basketball_bytes(dict(triangles=tris,texture=tex))

def reopen(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    return bpy.data.objects['HumanoidRig']

def run(dst,mode):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    package=dst/'Rodman'
    source=package/'rodman.blend'
    ball=(package/'rebound.asm').exists()
    before=ROOT/'extra_characters/_RodmanFoundation/Rodman' if ball else BASE
    original=before/'rodman.blend'
    assert sha(original)==('2ee5b43181216ee7160e3741924ff77c359ed05daa059205eb6e78eb11ef92f9'
                           if ball else 'd2a5df5f5b392289a87a533c503fc4dbc09f28c2a78150684c97359367fd1443')
    rig=reopen(original)
    original_bones=rig_record(rig)
    actions={a.name for a in bpy.data.actions}
    if ball:
        from scripts.rodman.foundation import shooting
    if mode=='author' and ball:
        bindings=read(before/'animation_sources.json')['bindings']
        shooting.revise(rig,bindings)
        apply_action(rig,'COURT_IDLE',0)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True)
    elif mode=='author':
        apply_action(rig,'RODMAN_IDLE_GROUNDED_V1',0)
        fit.fit(rig)
        bindings=read(BASE/'animation_sources.json')['bindings']
        for key,(duration,loop) in stance.CLIPS.items():
            a=stance.bake(rig,key)
            bindings[key]=dict(action=a.name,loop=loop)
        apply_action(rig,'COURT_IDLE',0)
        bpy.context.scene.frame_start=0
        bpy.context.scene.frame_end=95
        bpy.data.objects['Rodman_basketball'].hide_set(True)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True)
    else:
        bindings=read(package/'animation_sources.json')['bindings']
    rig=reopen(source)
    assert rig_record(rig)==original_bones and actions.issubset(bpy.data.actions.keys())
    profile=load_profile(package/'profile.json')
    main,model,report=export_model(profile,rig,(dst/'main.bin').read_bytes(),(dst/'character.bin').read_bytes())
    main,requests,_=append_bullet_dependency(profile,main)
    assert len(model)<256000
    print('Body',len(model),report['triangles'],flush=True)
    clips={}
    outputs={'main.bin':main,'character.bin':model,'main_reqlist.txt':requests,'basketball.bin':ball_data(profile)}
    for slot,b in bindings.items():
        action=bpy.data.actions[b['action']]
        data,detail=export_action(profile,rig,action,loop=b['loop'])
        print(slot,len(data),flush=True)
        rel='animations/'+slot+'.bin'
        if slot not in (shooting.REVISED if ball else stance.CLIPS):
            assert data==(before/rel).read_bytes(),slot
        outputs[rel]=data
        clips[slot]=dict(action=action.name,report=detail,markers=[(m.name,m.frame) for m in action.pose_markers])
        if slot in KIT:
            assert detail['duration_ticks']==KIT[slot]['duration']
            for marker,tick in KIT[slot]['markers'].items():
                assert dict(clips[slot]['markers'])[marker]==tick
    outputs['moves_data.asm']=move_data(clips,report)
    if ball:
        for f in ['main.bin','character.bin','moves_data.asm','basketball.bin','main_reqlist.txt']:
            assert outputs[f]==(before/f).read_bytes(),f
    assert outputs['basketball.bin']==(BASE/'basketball.bin').read_bytes()
    for rel,data in outputs.items():
        path=package/rel
        path.parent.mkdir(parents=True,exist_ok=True)
        if mode=='verify':
            assert path.read_bytes()==data,rel
        else:path.write_bytes(data)
    if mode=='author':
        save(package/'animation_sources.json',dict(bindings=bindings,source='rodman.blend',
            original_source_sha256=sha(original),preserved_actions=sorted(actions)))
        save(package/'foundation.json',dict(source_sha256=sha(source),model_sha256=sha(package/'character.bin'),
             body_bytes=len(model),held_display=report['held_football_display'],triangles=report['triangles'],
             total_actions=len(bpy.data.actions),clips=clips))
    print(mode,'verified',len(outputs),'resources')
if __name__=='__main__':
    dest,mode=sys.argv[sys.argv.index('--')+1:]
    run(Path(dest).resolve(),mode)
