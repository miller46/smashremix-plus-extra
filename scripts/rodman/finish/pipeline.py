"""Single-fighter checkpoints. Run inside the project's heavy_resource wrapper."""
import json,os,re,shutil,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human')]
from scripts.rodman.foundation import stage as base,review as R
from scripts.rodman.foundation.stage import sha,write,run
P5=ROOT/'extra_characters/_RodmanRebound/Rodman'
FINAL=ROOT/'extra_characters/_RodmanFinal/Rodman'
RULES=ROOT/'extra_characters/_BaseHuman/rules'

def create(out,level,verify,source=None):
    pkg=out/'Rodman'
    src=(ROOT/'extra_characters/_RodmanCourt/Rodman' if verify else FINAL) if level==6 else (FINAL if verify else P5)
    if source is not None:src=source
    assert json.loads((src.parent/'package.json').read_bytes())=={
        p.relative_to(src).as_posix():sha(p) for p in src.rglob('*') if p.is_file()}
    shutil.copytree(src,pkg)
    resources,main,model=base.read_donor(ROOT/'smashremix/roms/original.z64')
    assert base.derive_profile(resources,main,model)==R.read(pkg/'profile.json')
    (out/'main.bin').write_bytes(main)
    (out/'character.bin').write_bytes(model)
    if level>=5:
        from SSB import SSBtbl,N64
        table=SSBtbl.fromROM(N64((ROOT/'smashremix/roms/original.z64').read_bytes()))
        for slot,i in [('CLIFF_CATCH',0x631),('CLIFF_WAIT',0x632)]:
            data=bytes(table[i].extract('data'))
            a,b=[int.from_bytes(data[k:k+2],'big')*4 for k in (2,6)]
            assert a==104 and a<b
            (out/(slot+'.root')).write_bytes(data[a:b])
    blender=os.getenv('BLENDER_EXE','C:/Program Files/Blender Foundation/Blender 5.2/blender.exe')
    mode='verify' if verify else 'author'
    run(out,mode,[blender,'-t','2','--background','--disable-autoexec','--python-exit-code','1',
                   '--python',str(HERE/'bake.py'),'--',str(out),str(level),mode])
    if level==6:
        from scripts.rodman.polish import install
        install.files(pkg,FINAL,verify)
        if verify:
            assert R.read(src.parent/'package.json')=={p.relative_to(pkg).as_posix():sha(p) for p in pkg.rglob('*') if p.is_file()}
        return
    text=(P5/'main.asm').read_text()+'\n// Court movement, preserving native events.\n'
    for rule in ['HumanoidMotions','HumanoidAirMotions']:
        for line in (RULES/(rule+'.asm')).read_text().splitlines():
            if not line.startswith('Character.edit_') or re.search('_ANIM_(IDLE|WALK_\\w+|TURN),',line):continue
            if '_AIR_JUMP_B,' in line:line=line.replace('0x80000001','0x1')
            text+=line.replace('HUMANOID','RODMAN')+'\n'
    if level>=4:
        from scripts.rodman.finish.rules import attacks
        text=attacks(pkg,text,RULES)
    if level>=5:
        from scripts.rodman.finish.presentation import present
        text=present(pkg,text,RULES)
    (pkg/'main.asm').write_text(text,encoding='utf8',newline='\n')
    write(pkg/'court.json',dict(phase=level,bindings=len(R.read(pkg/'animation_sources.json')['bindings']),
        routes=len(re.findall(r'Character.edit_(?:menu_)?action_parameters\(RODMAN,\s*[\w.]+,\s*File\.RODMAN_ANIM_',text))))
    if verify:
        assert R.read(src.parent/'package.json')=={p.relative_to(pkg).as_posix():sha(p) for p in pkg.rglob('*') if p.is_file()}

def review(out):
    pkg=out/'Rodman'
    a,checks=R.avatar(pkg,bodies=out/'bodies')
    if R.read(pkg/'court.json')['phase']==6:
        from scripts.rodman.polish import review
        return review.make(out,a,checks)
    actors=[R.avatar(P5)[0],a,R.avatar(P5,True)[0],R.avatar(pkg,True)[0]]
    data=dict(actors=actors,width=400,height=376,ground=340,scale=.43)
    (out/'actors.json').write_text(json.dumps(data,separators=(',',':')))
    write(out/'motion.json',checks)
    def rows(file,keys):
        R.board(out/(file+'.png'),actors,[(1,k,t,angle) for k,angle,times in keys for t in times],
                5,195,238,.255)
    rows('stride',[('DASH',-67,[0,3,6,9,12]),('RUN',-83,[0,4,8,12,16]),
        ('RUN_TURN',-44,[0,6,11,19,26]),('RUN_BRAKE',-72,[0,5,10,20,30])])
    rows('flight',[(k,-64,[round(checks[k]['duration']*u/5) for u in range(5)]) for k in
                ['JUMP_F','JUMP_B','AIR_JUMP_F','AIR_JUMP_B','FALL','FALL_SPECIAL','LANDING_HEAVY']])
    if 'GRAB' in checks:
        from scripts.rodman.finish.timing import panels
        for key,shots in panels.items():rows(key,shots)
    if 'TAUNT' in checks:
        from scripts.rodman.finish.presentation import boards
        boards(rows,checks)
    print(out,len(checks),'clips ready',flush=True)

if __name__=='__main__':
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    v,phase,*ops=sys.argv[1:]
    assert re.fullmatch(r'P[0-9]+[a-z]?',v)
    out=base.HOME/v
    if 'verify' in ops or 'author' in ops:
        out.mkdir()
        create(out,int(phase),'verify' in ops)
    if 'review' in ops:review(out)
    if 'build' in ops:
        base.compile_rom(out)
        shutil.copyfile(base.HOME/'workspace/build/extra_characters/Rodman/main.asm',out/'installed.asm')
    if 'check' in ops:
        from scripts.rodman.foundation import audit
        audit.check(v)
    if int(phase)>=5:
        if 'check' in ops or 'match' in ops:
            from scripts.rodman.finish import match
            match.check(out)
        if int(phase)==6 and ('check' in ops or 'publish' in ops):
            from scripts.rodman.polish import review
            review.publish(out)
        elif 'check' in ops or 'publish' in ops:
            from scripts.rodman.finish import publish
            publish.publish(out)
