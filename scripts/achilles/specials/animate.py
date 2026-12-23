"""Bake the selected action group on the previous scene, reopen and export all bindings."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
ground='ground' in sys.argv
air='air' in sys.argv
throws='throws' in sys.argv
fury='fury' in sys.argv
polish='polish' in sys.argv
if fury or polish:
    sys.path[:0]=[str(Path(__file__).resolve().parents[1]/k) for k in ('polish','fury','throws')]
    if polish:from presentation import *
    else:from perform import *
    from stage import OUT,PARENT,DEST,dash_root
    from clinch import attach,META as GRIPS
    from scripts.scorpion.entrance_native16 import native_clip as entry_clip
elif throws:
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'throws'))
    from clinch import *
    from stage import OUT,PARENT,DEST,dash_root
elif air:
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'air'))
    from aerials import *
    from stage import OUT,PARENT,DEST,dash_root
elif ground:
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ground'))
    from normals import *
    from stage import OUT,PARENT,DEST,dash_root
else:
    from actions import *
    from setup_pass import OUT,PARENT,DEST
import export as rigging
import bpy
from mathutils import Matrix,Vector
from scripts.blitz_humanoid.export_animation import export_action

def read(path):return json.loads(path.read_bytes())
base=read(PARENT/'source-manifest.json')
assert read(PARENT/'profile.json')==rigging.profile
rigging.art.SCALE=rigging.profile['authoring_to_runtime'][0][0]
path=DEST/'achilles.blend'
def frame(slot,t):
    m=act(slot,t)
    return [Matrix(r[:,:3])@axis for r,axis in zip(m,rigging.basis)],Vector(m[1,:,3])

def bake():
    bpy.ops.wm.open_mainfile(filepath=str(PARENT/path.name),load_ui=False)
    rig=bpy.data.objects['HumanoidRig']
    rig.animation_data.action=None
    for slot,(n,loop,markers) in META.items():
        old=bpy.data.actions.get('ACHILLES_'+slot)
        if old:bpy.data.actions.remove(old)
        frames=[frame(slot,t) for t in range(n+1)]
        rigging.author(rig,slot,spec=(n,loop),frames=frames,markers=markers.items())
    focus='SELECTED' if polish else 'TAUNT' if fury else 'THROW_B' if throws else 'UAIR' if air else 'FSMASH' if ground else 'USP_GROUND'
    rig.animation_data.action=bpy.data.actions['ACHILLES_'+focus]
    sc=bpy.context.scene
    sc.frame_start=0
    sc.frame_end=META[focus][0]
    sc.frame_set(0)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)

def export():
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    rig=bpy.data.objects['HumanoidRig']
    mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH')
    geo,body=rigging.pack_model(mesh)
    for key in ('character.bin','main.bin','profile.json'):
        assert (DEST/key).read_bytes()==(PARENT/key).read_bytes(),key
    assert json.loads(json.dumps(geo))==base['geometry']
    clips=base['animations']
    specs={s:(r['report']['duration_ticks'],r['report']['loop']) for s,r in clips.items()}
    specs.update({s:(n,l) for s,(n,l,m) in META.items()})
    assert {act.name for act in bpy.data.actions}=={'ACHILLES_'+s for s in specs}
    routes=read(PARENT/'animation_sources.json')['bindings']
    for s,(n,loop) in specs.items():
        action=bpy.data.actions['ACHILLES_'+s]
        raw,report=export_action(rigging.profile,rig,action,loop=loop)
        packed,error=rigging.compact(raw,13200)
        if (fury or polish) and s in ('ENTRY_START','ENTRY_END'):
            packed=entry_clip(packed,n)
        if (throws and s in META) or ((fury or polish) and s in GRIPS):
            packed=attach(s,packed,rigging.profile)
        if s=='DASH_ATTACK':
            from scripts.scorpion.dash_layout import native_clip
            from scripts.scorpion.dash_decode import split_body
            visible=packed
            packed=native_clip(visible,dash_root())
            assert split_body(packed,visible)[1]==dash_root()
        if s in rigging.ROOT_PROGRAM_SHA:
            old=(PARENT/'animations'/(s+'.bin')).read_bytes()
            span=old[104:int.from_bytes(old[6:8],'big')*4]
            packed=rigging.native_clip(s,packed,span,span[:-2])
        assert report['duration_ticks']==n and len(packed)<=13648
        rel='animations/'+s+'.bin'
        if s not in META:assert packed==(PARENT/rel).read_bytes(),s
        elif 'repeat' in sys.argv:assert packed==(DEST/rel).read_bytes(),s
        else:(DEST/rel).write_bytes(packed)
        markers=[(m.name,m.frame) for m in action.pose_markers]
        if s in META:
            assert dict(markers)==META[s][2]
            routes[s]=dict(action=action.name,duration_ticks=n,loop=loop,markers=markers)
            print(s,n,len(packed),flush=True)
        clips[s]=dict(action=action.name,report=report,markers=markers,packed_tolerance=error)
    rigging.save(OUT/'motion.json',dict(clips=clips,routes=routes))
    print('Exported',len(clips),'actions.',len(clips)-len(META),'unrelated motions byte identical.')
if __name__=='__main__':
    if 'repeat' not in sys.argv:bake()
    export()
