"""Reopen the first edition. Bake revised actions and export all resources from the saved scene."""
from pathlib import Path
import json,sys,os,hashlib,struct
import bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent
ROOT=D.parents[2]
sys.path[:0]=[str(ROOT),str(D)]
from scripts.blitz_humanoid.profile import load_profile
from scripts.blitz_humanoid.export_animation import export_action
from scripts.blitz_humanoid.export_model import export_model
from scripts.blitz_humanoid.animation import decode_tracks,serialize_tracks,_command,_values,BITS,TRS_FLAGS
from scripts.scorpion.air_layout import body_scripts
import tailor,acting,solve

def save(path,v):path.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf8',newline='\n')
def sha(data):return hashlib.sha256(data).hexdigest()

def shrink(track,tol):
    ticks=[track.sample(i) for i in range(track.duration+1)]
    axes=[i for i in range(9) if any(p[i]!=ticks[0][i] for p in ticks)]
    flags=sum(1<<BITS[i] for i in axes)
    b=bytearray(_command(10,TRS_FLAGS)+_values(tuple(round(x) for x in ticks[0])))
    def segment(l,r):
        peak=tol;cut=None
        for i in axes:
            a=ticks[l][i];s=(ticks[r][i]-a)/(r-l)
            for j in range(l+1,r):
                e=abs(ticks[j][i]-a-s*(j-l))
                if e>peak:peak=e;cut=j
        if cut:
            segment(l,cut);segment(cut,r)
        elif axes:b.extend(_command(2,flags,r-l)+_values([round(ticks[r][i]) for i in axes]))
        else:b.extend(_command(1,duration=r-l))
    segment(0,track.duration)
    b.extend(_command(13)+struct.pack('>h',-len(b)-2) if track.loop else _command(0))
    return bytes(b)+bytes(-len(b)%4)

def compact(data):
    tracks=decode_tracks(data,26)
    if len(data)<12700:return data,0
    for tolerance in (.75,1.,1.5,2.0,2.5):
        packed=serialize_tracks({i:shrink(tr,tolerance) for i,tr in tracks.items()},26)
        if len(packed)>12700:continue
        dst=decode_tracks(packed,26)
        for i,tr in tracks.items():
            assert all(max(abs(a-b) for a,b in zip(tr.sample(t),dst[i].sample(t)))<=tolerance+.001 for t in range(tr.duration+1))
        return packed,tolerance
    raise ValueError(('animation too large',len(packed)))

def open_rig(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    return bpy.data.objects['HumanoidRig']

def run(out,mode):
    home=out.parent
    pkg=out/'Mises';old=home/'prior'
    profile=load_profile(pkg/'profile.json')
    src=pkg/'mises.blend'
    bindings=json.loads((old/'animation_sources.json').read_bytes())
    if mode=='author':
        assert sha((old/'mises.blend').read_bytes())=='b82287921de1b40d6bd72a817dee3ddfebc13dfda9f624fe1f87c58041207cce'
        rig=open_rig(old/'mises.blend')
        rig.animation_data.action=None
        for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
        tailor.fit(rig)
        actor=solve.Skeleton(rig,profile)
        for k,(n,loop) in acting.SLOTS.items():
            poses=[acting.frame(k,t,n) for t in range(n+1)]
            if loop:poses[-1]=poses[0]
            action=actor.bake(k,poses)
            bindings[k]=dict(action=action.name,loop=loop)
        rig.animation_data.action=bpy.data.actions['SEMINAR_IDLE']
        scene=bpy.context.scene;scene.frame_set(0);scene.frame_end=111;scene.render.fps=60
        rig.show_in_front=False
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active;v.overlay.show_overlays=False;v.shading.color_type='MATERIAL'
                v.region_3d.view_location=(0,-.08,.98);v.region_3d.view_distance=3.55
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(src),compress=True)
        save(pkg/'animation_sources.json',bindings)
    rig=open_rig(src)
    bindings=json.loads((pkg/'animation_sources.json').read_bytes())
    main,model,info=export_model(profile,rig,(home/'main.bin').read_bytes(),(home/'character.bin').read_bytes())
    assert len(model)<0x3fffc
    info.pop('packed_triangles')
    import suits
    main,model=suits.assemble(profile,main,model,info)
    clips={}
    print('model',len(model),info['triangles'],flush=True)
    bodydir=out/'body';bodydir.mkdir(exist_ok=True)
    for k,b in bindings.items():
        a=bpy.data.actions[b['action']]
        raw,report=export_action(profile,rig,a,loop=b['loop'])
        packed,tol=compact(raw)
        (bodydir/(k+'.bin')).write_bytes(packed)
        mixed=ROOT/'extra_characters/_BaseHuman/roots'/(k+'.bin')
        if mixed.exists():
            parts=body_scripts(packed)
            packed=serialize_tracks({0:mixed.read_bytes(),**{i+1:parts[i] for i in range(25)}},26)
        f=pkg/'animations'/(k+'.bin')
        assert len(packed)<=13648
        print(k,len(packed),tol,flush=True)
        if mode=='author':f.write_bytes(packed)
        assert f.read_bytes()==packed
        clips[k]=dict(**b,ticks=report['duration_ticks'],sha256=sha(packed),bytes=len(packed),tolerance=tol)
    for name,data in [('main.bin',main),('character.bin',model)]:
        if mode=='author':(pkg/name).write_bytes(data)
        assert (pkg/name).read_bytes()==data
    save(pkg/'export-manifest.json',dict(source=sha(src.read_bytes()),model=info,clips=clips))
    print('Reopened',len(clips),'actions',flush=True)
if __name__=='__main__':
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    run(Path(sys.argv[-2]),sys.argv[-1])
