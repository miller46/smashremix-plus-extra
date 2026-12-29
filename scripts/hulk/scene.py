"""Create or reopen the self-contained scene, then export one model and all Actions."""
from pathlib import Path
import sys, json, os
import bpy

sys.path.insert(0,str(Path(__file__).parent))
from source import WORK, BASE, ROOT, PKG, sha, write
sys.path.append(str(ROOT/'.venv/Lib/site-packages'))
from scripts.base_human.scene import load, save, export_motion, sample, key_clip
from scripts.blitz_humanoid.profile import load_profile, read_donor, chain
from scripts.blitz_humanoid.model import build_model
from scripts.scorpion.source_contract import action_fingerprint
import skin

assert os.getenv('BLITZ_HEAVY_LOCK_HELD')=='1'
version,mode=sys.argv[sys.argv.index('--')+1:]
out=WORK/version
scene=PKG/'hulk.blend'
if mode=='seed':
    rig=load(BASE/'motions.blend')
    profile=load_profile(BASE/'profile.json')
    write(PKG/'profile.json',profile)
    skin.author(rig,profile)
    slots=json.loads((BASE/'bindings.json').read_bytes())
    for slot,b in slots.items():
        act=bpy.data.actions[b['action']]
        b['action']=act.name='HULK_'+slot
    write(PKG/'bindings.json',slots)
    sample(rig,bpy.context.scene,bpy.data.actions['HULK_IDLE'],0)
    save(scene)

profile=load_profile(PKG/'profile.json')
rig=load(scene)
slots=json.loads((PKG/'bindings.json').read_bytes())
if mode not in ('seed','export'):
    if 'refit' in mode:
        bpy.data.objects.remove(bpy.data.objects['Hulk'],do_unlink=True)
        skin.author(rig,profile)
    if mode!='refit':
        import acting
        acting.author(mode,profile,rig,slots,key_clip)
    if mode=='clap' or 'combat' in mode or mode=='refit':
        skin.palms(profile)
    write(PKG/'bindings.json',slots)
    sample(rig,bpy.context.scene,bpy.data.actions['HULK_IDLE'],0)
    rig=save(scene)
resources,native,model=read_donor(ROOT/'smashremix/roms/original.z64')
triangles=skin.collect(profile)
main,body,report=build_model(profile,native,model,triangles)
for key,blob in [('main',main),('character',body)]:
    r=resources[key]
    assert chain(blob,r['table_head'])
    entries=(BASE/'rules'/(key+'_reqlist.txt')).read_text().splitlines()
    assert entries[-1]=='END OF REQ LIST'
    assert list(r['dependencies'])==[resources['character']['file_id'] if row.startswith('$') else
                                     int(row[:4],16) for row in entries[:-1]]
if 'combat' in mode or (PKG/'suits.asm').exists():
    import costumes,clap
    variants=clap.variants(profile,native,model,skin.collect(profile,opened=True))
    main,body=costumes.assemble(profile,main,body,report,variants)
write(out/'model.json',report)
print('Mesh',len(body),len(triangles),flush=True)
anim=PKG/'animations'
anim.mkdir(exist_ok=True)
bindings={}
cache=WORK/'clips'
cache.mkdir(exist_ok=True)
for slot,b in slots.items():
    action=bpy.data.actions[b['action']]
    key=action_fingerprint(action)
    import hashlib
    identity=hashlib.sha256(json.dumps([slot,b,key,sha(PKG/'profile.json'),
        sha(ROOT/'scripts/blitz_humanoid/export_animation.py'),sha(ROOT/'scripts/base_human/scene.py')]).encode()).hexdigest()
    folder=cache/identity
    index=folder/'info.json'
    if mode not in ('export','replaycombat') and index.exists():
        info=json.loads(index.read_bytes())
    else:
        folder.mkdir(exist_ok=True)
        info=export_motion(rig,action,slot,b['loop'],folder)
        write(index,info)
    assert info['source']==key and info['sha256']==sha(folder/(action.name+'.bin'))
    for ext in ('.bin','.body'):
        filename=action.name+ext
        (out/filename).write_bytes((folder/filename).read_bytes())
    bindings[slot]=info
    print(slot, info['duration_ticks'],flush=True)
for slot,b in bindings.items():
    (anim/(slot+'.bin')).write_bytes((out/(b['action']+'.bin')).read_bytes())
(PKG/'main.bin').write_bytes(main)
(PKG/'character.bin').write_bytes(body)
write(PKG/'animation_sources.json',bindings)
