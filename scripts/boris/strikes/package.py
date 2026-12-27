"""Build Boris from the delivered R53 data, leaving the shared worktree alone."""
from argparse import Namespace
from pathlib import Path
import hashlib, json, os, shutil, subprocess, sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from scripts import humanoid_pipeline as pipeline

D=ROOT/'artifacts/boris-strikes'
BASE=ROOT/'artifacts/recovery-r53'
OLD=BASE/'workspace/extra_characters/Boris'
SOURCE=ROOT/'roster/r50/Boris'
read=lambda f:json.loads(f.read_bytes())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()


def save(file,data):
    file.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8',newline='\n')


def configure(pkg):
    moves=read(SOURCE/'melee.json')
    bindings=read(SOURCE/'animation_sources.json')
    moves['reference']='Ordinary closed hands for A. The right Slapper variant belongs to the last Down B selection only.'
    moves['slap']=dict(slot='SLAP',action='STRIKE_SLAP',family='special',actions=[236,237],size=2,
        flags=1,native_flags=0,loop=False,duration=39,markers=dict(HIT_1_ON=11,HIT_1_OFF=17),
        hits=[dict(hand='right',damage=14,angle=42,bkb=26,kbg=91,fkb=0,radius=88,
                   offset=[45,0,0],on='HIT_1_ON',off='HIT_1_OFF')])
    for m in [*moves['moves'],moves['slap']]:
        s=m['slot']
        if m['family'] in ('getup','ledge','ledge_start'):
            for hit in m['hits']:
                hit['radius']=77 if m['family']=='getup' else 49
                if m['family']=='ledge':
                    hit['inside']=[16,112,-92,85,95]
            continue
        m['action']='STRIKE_'+s
        bindings[s]=dict(action=m['action'],loop=m['loop'])
        for i,hit in enumerate(m['hits']):
            foot=s.startswith('FTILT') or s in ('DTILT','DSMASH','NAIR','BAIR','DAIR')
            if foot:
                hit.pop('hand')
                hit.update(foot='right',offset=[0,0,0],radius=88 if s=='DSMASH' else 79,
                           inside=[26,115,0,0,83])
            elif s!='SLAP':
                hit.update(offset=[23,0,0],radius=85 if m['size']==4 else 70)
                hit['inside']=[9 if hit['hand']=='left' else 15,55,0,0,78]
            if s.startswith('JAB') or s=='RAPID_LOOP':
                hit['inside']=[0,0,338,181,85]
            if s.startswith('FSMASH') or s in ('DASH_ATTACK','SLAP'):
                hit['inside']=[0,0,365 if s=='FSMASH_HIGH' else 329,200,101]
            if s.startswith('FTILT'):
                hit['inside']=[0,0,370 if s=='FTILT_HIGH' else 317 if s=='FTILT_MIDHIGH' else 268,166,96]
            if s in ('UTILT','USMASH'):
                # Track the underside of the elbow on the first rising tick.
                hit['inside']=[9,34,38,0,105]
            if s=='DSMASH':
                hit['inside']=[0,0,131,-173 if i else 173,90]
    save(pkg/'melee.json',moves)
    save(pkg/'animation_sources.json',bindings)


def author(pkg):
    pkg.mkdir(parents=True)
    inputs=read(BASE/'candidate/sources.json')['Boris']
    for k,digest in inputs.items():
        for parent in (OLD,SOURCE,ROOT/'extra_characters/Boris',ROOT/'artifacts/contact-r49/final/matched/Boris'):
            f=parent/k
            if f.is_file() and sha(f)==digest:
                if k!='boris.blend':
                    (pkg/k).parent.mkdir(exist_ok=True,parents=True)
                    shutil.copyfile(f,pkg/k)
                break
        else:raise ValueError(k)
    assert sha(SOURCE/'boris.blend')==inputs['boris.blend']
    configure(pkg)
    exe,_=pipeline.find_blender(None)
    subprocess.run([exe,'-b','--disable-autoexec',SOURCE/'boris.blend','--threads','2','--python-exit-code','1',
                    '-P',HERE/'author.py','--',pkg],check=True,timeout=600,cwd=ROOT)


def export(pkg):
    pipeline.PACKAGE=pkg
    with pipeline.package_lock():
        report=pipeline.export(Namespace(blend=pkg/'boris.blend',rom=ROOT/'smashremix/roms/original.z64',
                                         blender=None,action=None,timeout_seconds=1200))
    save(pkg.parent/'export.json',report)
    print(report['exporter_report'])


if __name__=='__main__':
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    pkg=D/sys.argv[1]/'Boris'
    for step in sys.argv[2:]:
        {'author':author,'export':export,'configure':configure}[step](pkg)
