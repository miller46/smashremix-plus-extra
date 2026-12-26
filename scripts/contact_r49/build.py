"""R49 overlay on R48's exact matched packages. No writes through links."""
from pathlib import Path
import hashlib
import os
import inspect
import subprocess
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1])]
import build_roster_r45 as b
from build_roster_r45 import ROOT, ROM, digest, read, write, lease

OLD = ROOT/'artifacts/landing-r48'
BASE = OLD/'candidate'
R48 = '082b593e38c1e7ef7efb7295605eff323056233abe7549d223f493f40e866c91'
DEST = b.DEST = ROOT/'artifacts/contact-r49'/sys.argv[1]
W = b.W = DEST/'workspace'
OUT = b.OUT = DEST/'candidate'
b.RELEASE = 'EXTRA34-20261225R49-CONTACT-SRAM96.z64'


def stage():
    prev = read(BASE/'qualification.json')
    assert prev['passed'] and prev['rom'] == R48 == digest(BASE/ROM) == digest(ROOT/'Playtest'/prev['release'])
    W.mkdir(parents=True)
    OUT.mkdir()
    for name in ('src','build','extra_characters','smashremix','extra_graphics','extra_resources',
                 'extra_imports','extra_music','extra_stages','extra_toggles','scripts','templates'):
        shutil.copytree(OLD/'workspace'/name, W/name, copy_function=os.link,
                        ignore=shutil.ignore_patterns('.git','__pycache__'))
    for name in ('main.asm','patch_extra.bat','version.txt','ini.txt','rdb.txt'):
        shutil.copyfile(OLD/'workspace'/name,W/name)
    for name in ('sources.json','sram-layout.json','sfx.json','unsigned.json'):
        shutil.copyfile(BASE/name,OUT/name)
    shutil.copyfile(BASE/'File.asm', W/'src/File.asm')
    b.delay()


def replace(path,data):
    tmp = path.with_suffix('.r49-tmp')
    with tmp.open('xb') as stream:
        stream.write(data)
    os.replace(tmp,path)
    assert path.stat().st_nlink == 1


def patch():
    record = read(OUT/'sources.json')
    changes = {}
    def update(name,rel,op):
        before = record[name][rel]
        for base in (W/'extra_characters', W/'build/extra_characters'):
            path = base/name/rel
            if base.parent==W:
                assert digest(path)==before
            replace(path,op(path.read_bytes()))
            if base.parent==W:
                changes[name+'/'+rel]=[before,digest(path)]
                record[name][rel]=digest(path)
    for rel in ('BorisLifecycle.asm','lifecycle_data.asm'):
        def lifecycle(data):
            assert data==(OLD/'workspace/extra_characters/Boris'/rel).read_bytes()
            return (ROOT/'extra_characters/Boris'/rel).read_bytes()
        update('Boris',rel,lifecycle)
    from contact import apply
    apply(W,update,replace)
    write(OUT/'changes.json',changes)
    write(OUT/'sources.json',record)


def build():
    stage()
    patch()
    b.assemble()
    record, old = [read(p/'build.json') for p in (OUT,BASE)]
    for key in ('packages','file_definitions_sha256'):
        assert old[key]==record[key],key
    assert digest(OUT/'sram-layout.json')==digest(BASE/'sram-layout.json')
    assert R48==digest(BASE/ROM)!=record['rom_sha256']


def verify(keys):
    import verify_roster_r45 as checks
    checks.info=read(OUT/'build.json')
    checks.sha=checks.info['rom_sha256']
    checks.ids=checks.info['packages']
    assert digest(checks.R)==checks.sha and digest(checks.S)==checks.info['symbols_sha256']
    checks.L=checks.symbols(checks.S)
    assert checks.compiled_fighter_count(checks.L)==131
    key, = keys
    if key=='mundo':
        # Validate R49's matched inputs, including the new poses, rather than
        # supplying the fixture with its original M09 source directory.
        def folder(name):
            assert name=='DrMundo'
            dest=DEST/name
            dest.mkdir(exist_ok=True)
            for p,n in [(checks.R,ROM),(checks.S,'logfile.log'),(checks.S,'symbols.log'),(OUT/'File.asm','File.asm')]:
                target=dest/n
                if not target.exists(): os.link(p,target)
                assert target.samefile(p)
            inputs=read(OUT/'sources.json')[name]
            assert b.inventory(DEST/'matched'/name)==inputs
            write(dest/'build.json',dict(sha256=checks.sha,inputs=inputs,id=checks.ids[name.upper()]))
            return dest
        checks.fixture_folder=folder
        scoped(checks,checks.fighter,'check.WORK=W',"check.WORK=W\n        check.PKG=DEST/'matched'/name")
    elif key=='ring':
        scoped(checks,checks.ring,"A/'n56/workspace/extra_characters'/name","DEST/'matched'/name")
    elif key=='release':
        checks.sources=matched
    elif key in ('pressure','queues'):
        from stability_r46 import probe
        probe.DEST=DEST
        if key=='pressure':
            probe.run(probe.BASE)
            probe.run(OUT)
            assert read(DEST/'after.json')['sha256']==checks.sha
        else:
            probe.queues(OUT)
            assert read(OUT/'queues.json')['sha256']==checks.sha
        (OUT/(key+'.ok')).write_text(checks.sha)
        return
    elif key in ('landing','sprites'):
        if key=='landing':
            from stability_r46 import slide_landing
            landing(checks,slide_landing)
            assert read(OUT/'landing.json')['rom']==checks.sha
        else:
            checks.child('sprites',['tests/test_bomberman_sprite_runtime.py','--rom',checks.R,
                      '--symbols',checks.S,'--out',OUT/'sprites.json'])
            data=read(OUT/'sprites.json')
            assert data['passed'] and data['world_draw'] and data['rom_sha256']==checks.sha
            assert data['symbols_sha256']==checks.info['symbols_sha256']
        (OUT/(key+'.ok')).write_text(checks.sha)
        return
    checks.run(keys)


def landing(checks,slide):
    # R47's snapshot has absolute callbacks. Prove their original identities
    # and retrieve the corresponding R49 pointers from the actual action row
    # and the compiled special's cleanup installation, before rebasing them.
    import struct
    import tempfile
    r46=b.A/'stability-r46/candidate'
    r47=b.A/'billboards-r47/candidate'
    fp=0x80268E40
    mixed=r47.parent/'live/b09/guest.ram'
    snapshot=bytearray(mixed.read_bytes())
    a=slide.replay(r46,r46.parent/'live/trigger3/guest.ram',0x802677A0,False)
    old=slide.replay(r47,mixed,fp,False)
    ref=slide.replay(BASE,mixed,fp,True)
    previous=checks.symbols(r47/'symbols.log')
    L=checks.L
    image=checks.CssRom(checks.R)
    for act in (0xe6,0xe7,0xeb,0xee):
        assert image.word(L['Character.SUBZERO_action_array']+20*(act-0xdc)+16)==L['SubZeroSpecials.map_']
    initial=L['SubZeroSpecials.initial_']
    code=image.block(initial,L['SubZeroSpecials.active_']-initial)
    cleanup=L['SubZeroSpecials.cleanup_']
    op=struct.pack('>III',0x3c090000|(cleanup>>16),0x35290000|(cleanup&65535),0xad090a0c)
    assert code.count(op)==1,'Expected compiled cleanup_ in t1, stored at 0xA0C(t0)'
    changes={}
    for offset,label in ((0x9e4,'map'),(0xa0c,'cleanup')):
        at=fp+offset-0x80000000
        symbol='SubZeroSpecials.'+label+'_'
        before=struct.unpack_from('>I',snapshot,at)[0]
        assert before==previous[symbol]
        struct.pack_into('>I',snapshot,at,L[symbol])
        changes[label]=[hex(before),hex(L[symbol])]
    with tempfile.TemporaryDirectory(dir=DEST) as tmp:
        path=Path(tmp)/'guest.ram'
        path.write_bytes(snapshot)
        current=slide.replay(OUT,path,fp,True)
    assert current['target']==hex(L['SubZeroSpecials.land_'])
    assert current['projection']==ref['projection']
    assert old['capture']==digest(mixed)
    write(OUT/'landing.json',dict(rom=checks.sha,R46=a,R47=old,R48=ref,R49=current,rebased=changes))


def scoped(module,method,before,after):
    src=inspect.getsource(method)
    assert src.count(before)==1
    exec(compile(src.replace(before,after),module.__file__,'exec'),vars(module))


def matched():
    # The lean assembly workspace omits authoring scenes and manifests.
    # Reunite them with their own package using the release inventory.
    expected=read(OUT/'sources.json')
    frozen=read(BASE/'sources.json')
    originals=b.sources()
    assert set(expected)==set(frozen)==set(originals)
    delta={n+'/'+k for n in frozen for k in frozen[n] if expected[n][k]!=frozen[n][k]}
    assert delta==set(read(OUT/'changes.json'))
    for name in ('Boris','SubZero','Scorpion','Skellington','DrMundo'):
        dest=DEST/'matched'/name
        for rel,sha in expected[name].items():
            path=dest/rel
            if not path.exists():
                origin=W/'extra_characters'/name/rel
                if not origin.is_file():
                    origin=originals[name][0]/rel
                assert digest(origin)==sha,origin
                path.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(origin,path)
        assert b.inventory(dest)==expected[name],name
        originals[name]=(dest,expected[name])
    return originals


def suite():
    prior=read(BASE/'qualification.json')
    failures=[]
    sha=read(OUT/'build.json')['rom_sha256']
    for args in ([],[DEST.name]):
        audit=subprocess.run([sys.executable,'-B',HERE/'audit.py',*args],cwd=ROOT)
        if audit.returncode: failures.append('audit')
    review=subprocess.run([sys.executable,'-B',HERE/'review.py',DEST.name],cwd=ROOT)
    if review.returncode: failures.append('comparison')
    charts=subprocess.run([sys.executable,'-B',HERE/'chart.py',DEST.name],cwd=ROOT)
    if charts.returncode: failures.append('chart')
    for key in ('up','jab1','jab2','catch','throws'):
        receipt=OUT/('scene-'+key+'.json')
        if receipt.exists() and read(receipt)['passed'] and read(receipt)['rom']==sha:
            continue
        test=subprocess.run([sys.executable,'-B','-u',HERE/'scenes.py',DEST.name,key],cwd=ROOT)
        if test.returncode:
            print('FAILED',key,flush=True)
            failures.append(key)
    matched()
    long=['tests','matchup','scorpion','skellington']
    for key in [g for g in prior['gates'] if g not in long]+long:
        ok=OUT/(key+'.ok')
        if ok.is_file() and ok.read_text()==sha: continue
        print('Start',key,flush=True)
        result=subprocess.run([sys.executable,'-B','-u',__file__,DEST.name,key],cwd=ROOT)
        if result.returncode or not ok.exists() or ok.read_text()!=sha:
            failures.append(key)
            print('FAILED',key,flush=True)
    assert not failures,failures
    print('Passed',len(prior['gates']),'offline gates',sha)


if __name__=='__main__':
    lease()
    for key in sys.argv[2:]:
        if key=='build':
            build()
        elif key=='suite':
            suite()
        elif key=='throws':
            from check_throw_pair import verify as throws
            throws(OUT,'Boris')
        else:
            verify([key])
