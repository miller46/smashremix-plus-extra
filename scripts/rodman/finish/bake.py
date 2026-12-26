"""Author on a copy of the rebound source. Always reopen the saved file for export."""
import hashlib,os,sys
from pathlib import Path
import bpy
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from scripts.rodman.foundation import author as A, stance
from scripts.rodman.finish import motion
from scripts.blitz_humanoid.animation import serialize_tracks
from scripts.scorpion.air_layout import body_scripts

P5=ROOT/'extra_characters/_RodmanRebound/Rodman'
ROOTS=ROOT/'extra_characters/_BaseHuman/roots'
MIXED={'RUN_TURN','JUMP_B','DASH_ATTACK','ENTRY_START','ENTRY_END'}

def run(dst,level,verify):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    pkg=dst/'Rodman'
    polished=level==6
    prior=ROOT/'extra_characters/_RodmanFinal/Rodman' if polished else P5
    original=prior/'rodman.blend'
    source=pkg/'rodman.blend'
    rig=A.reopen(original)
    bones=A.rig_record(rig)
    actions=set(bpy.data.actions.keys())
    sets=[(motion.MOVEMENT,motion.LOOPS,motion.move,{})]
    if level>=4:
        from scripts.rodman.finish import contact
        sets.append((contact.MOVES,set(),contact.pose,contact.MARKERS))
    if level>=5:
        from scripts.rodman.finish import show
        sets.append((show.MOVES,show.LOOPS,show.pose,show.MARKERS))
    bindings=A.read(pkg/'animation_sources.json')['bindings']
    if not verify:
        if polished:
            from scripts.rodman.polish import plays
            sets=[]
            plays.author(rig,A.load_profile(pkg/'profile.json'),bindings)
        for group,loops,pose,marks in sets:
            for k,n in group.items():
                loop=k in loops
                if k=='DASH':
                    from scripts.rodman.finish.contact import plant
                    def drive(rest,key,t,duration):
                        return plant(rest,motion.move(rest,key,t,duration))
                    a=stance.bake(rig,k,timing=(n,loop),pose=drive)
                else:a=stance.bake(rig,k,timing=(n,loop),pose=pose)
                for label,t in marks.get(k,{}).items():a.pose_markers.new(label).frame=t
                bindings[k]=dict(action=a.name,loop=loop)
        A.apply_action(rig,'COURT_IDLE',0)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True)
    rig=A.reopen(source)
    assert A.rig_record(rig)==bones and actions.issubset(bpy.data.actions.keys())
    profile=A.load_profile(pkg/'profile.json')
    main,model,report=A.export_model(profile,rig,(dst/'main.bin').read_bytes(),(dst/'character.bin').read_bytes())
    main,requests,_=A.append_bullet_dependency(profile,main)
    clips={}
    outputs={'main.bin':main,'character.bin':model,'main_reqlist.txt':requests,'basketball.bin':A.ball_data(profile)}
    (dst/'bodies').mkdir()
    for k,b in sorted(bindings.items(),key=lambda item:not item[1]['loop']):
        a=bpy.data.actions[b['action']]
        print('Encoding',k,flush=True)
        raw,detail=A.export_action(profile,rig,a,loop=b['loop'])
        if k in MIXED or k.startswith('CLIFF'):
            (dst/'bodies'/(k+'.bin')).write_bytes(raw)
            parts=body_scripts(raw)
            root=(ROOTS/(k+'.bin') if k in MIXED else dst/(k+'.root')).read_bytes()
            raw=serialize_tracks({0:root,**{i+1:parts[i] for i in range(25)}},26)
            detail.update(sha256=hashlib.sha256(raw).hexdigest(),native_bytes=len(raw))
        outputs['animations/'+k+'.bin']=raw
        print(k,len(raw),flush=True)
        clips[k]=dict(action=a.name,report=detail,markers=[(m.name,m.frame) for m in a.pose_markers])
    outputs['moves_data.asm']=A.move_data(clips,report)
    for rel,data in outputs.items():
        if polished:
            if rel in ('main.bin','main_reqlist.txt') or (rel.startswith('animations/') and not
                    bindings[Path(rel).stem]['action'].startswith('COURT_P9_')):
                assert data==(prior/rel).read_bytes(),rel
        elif (P5/rel).exists():assert data==(P5/rel).read_bytes(),rel
    if level>=5:
        from scripts.rodman.finish.colors import variants
        outputs['character.bin'],heads=variants(model,profile,baseline=(P5/'character.bin').read_bytes() if polished else None)
        (dst/'heads.json').write_text(str(heads))
    for rel,data in outputs.items():
        if verify:assert (pkg/rel).read_bytes()==data,rel
        else:(pkg/rel).write_bytes(data)
    if not verify:
        A.save(pkg/'animation_sources.json',dict(bindings=bindings,source='rodman.blend',
            original_source_sha256=A.sha(original),preserved_actions=sorted(actions)))
        A.save(pkg/'foundation.json',dict(source_sha256=A.sha(source),model_sha256=A.sha(pkg/'character.bin'),
            body_bytes=len(outputs['character.bin']),held_display=report['held_football_display'],
            triangles=report['triangles'],total_actions=len(bpy.data.actions),clips=clips))

if __name__=='__main__':
    path,level,mode=sys.argv[sys.argv.index('--')+1:]
    run(Path(path),int(level),mode=='verify')
