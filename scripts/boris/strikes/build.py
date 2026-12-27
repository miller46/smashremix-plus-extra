"""Private single-character build using the locked root interpreter and the stock wrapper."""
from package import ROOT,D,HERE,OLD,BASE,sha,read,save,configure,export
import sys, subprocess, shutil
sys.path[:0]=[str(ROOT/'scripts/roster_r50'),str(ROOT/'scripts')]
import rebuild
from rebuild import build


def stage(folder):
    build.DEST=build.b.DEST=folder
    build.W=build.b.W=folder/'workspace'
    build.OUT=build.b.OUT=folder/'pinned'
    build.OLD=folder/'overrides'
    build.RELEASE='BORIS-STRIKES-SRAM32.z64'
    rebuild.stage()
    w=build.W
    src=ROOT/'scripts'
    (w/'scripts/boris').mkdir(parents=True,exist_ok=True)
    for name in ('export_owned130.py','public_owned130.py'):
        shutil.copyfile(src/'boris'/name,w/'scripts/boris'/name)
    wrapper=(src/'build-boris.ps1').read_text()
    line=r"$python = Join-Path $repo '.venv\Scripts\python.exe'"
    assert wrapper.count(line)==1
    (w/'scripts/build-boris.ps1').write_text(wrapper.replace(line,"$python = '"+sys.executable+"'"))
    assert sha(w/'smashremix/src/InputDelay.asm')==sha(ROOT/'src/InputDelay.asm')==sha(ROOT/'smashremix/src/InputDelay.asm')


def finish(pkg):
    # Preserve the previous pinned, post-export overlays. Nothing in this
    # pass edits the source inputs for the keyboard, ledges or select pose.
    inputs=read(BASE/'candidate/sources.json')['Boris']
    report=read(pkg.parent/'export.json')
    assert sha(pkg/'boris.blend')==report['source_sha256']['blend']
    for k in ('profile','animation_sources','melee','weapons','up_special'):
        assert sha(pkg/(k+'.json'))==report['source_sha256'][k]
    for k in ('usp_data.asm','animations/LEDGE_QUICK2.bin','animations/LEDGE_SLOW2.bin','animations/SELECTED.bin'):
        assert sha(OLD/k)==inputs[k]
        shutil.copyfile(OLD/k,pkg/k)
    text=(OLD/'BorisWeaponVisuals.asm').read_text()
    # Delegate every A status, including landings, to the same native fists
    # used by the taunt. Selection still drives the default right-hand draw.
    at=text.index('        beqz    t4, _weapon')
    end=text.index('        _melee:',at)
    text=text[:at]+"""        bnez    t4, _taunt
        nop
        b       _weapon
        nop
"""+text[end:]
    (pkg/'BorisWeaponVisuals.asm').write_text(text)
    main=(OLD/'main.asm').read_text()
    main=main.replace('native 0xEC/0xED stay unreachable.', '0xEC/0xED belong to the slap.')
    main=main.replace('so 0xEC/0xED remain unreachable native records.', 'leaving two slots for the slap.')
    main=main.replace('include "./BorisLifecycle.asm"', 'include "./BorisLifecycle.asm"\ninclude "./BorisSlap.asm"')
    (pkg/'main.asm').write_text(main)
    shutil.copyfile(HERE/'slap.asm',pkg/'BorisSlap.asm')
    current={f.relative_to(pkg).as_posix():sha(f) for f in pkg.rglob('*') if f.is_file()}
    changes={k:v for k,v in current.items() if inputs.get(k)!=v}
    allowed={'main.asm','BorisSlap.asm','BorisWeaponVisuals.asm','melee.json','melee_data.asm',
             'animation_sources.json','weapons_data.asm','boris.blend'}
    allowed.update('animations/'+k+'.bin' for k,row in read(pkg/'animation_sources.json').items()
                   if row['action'].startswith('STRIKE_'))
    assert set(inputs)<=set(current) and set(changes)==allowed,(set(changes)^allowed)
    save(pkg.parent/'sources.json',current)
    save(pkg.parent/'delta.json',changes)


def compile_scoped(folder,pkg):
    w=folder/'workspace'
    path=w/'extra_characters/Boris'
    shutil.copytree(pkg,path,dirs_exist_ok=True)
    assert {f.relative_to(path).as_posix():sha(f) for f in path.rglob('*') if f.is_file()}==read(pkg.parent/'sources.json')
    with (folder/'compile.log').open('ab') as out:
        subprocess.run(['pwsh.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',
                        w/'scripts/build-boris.ps1','-SkipExport'],cwd=w,stdout=out,stderr=subprocess.STDOUT,
                       check=True,timeout=1200)
    result=read(w/'artifacts/boris/builds/latest-build.json')
    dest=pkg.parent/'candidate'
    dest.mkdir()
    for f,g in [('ssb64asm_extra.z64','ssb64asm_extra.z64'),('logfile.log','symbols.log'),
                ('output.log','output.log'),('src/File.asm','File.asm'),('build/sram-layout.json','sram-layout.json')]:
        shutil.copyfile(w/f,dest/g)
    assert sha(w/'src/InputDelay.asm')==sha(ROOT/'smashremix/src/InputDelay.asm')
    assert sha(dest/'ssb64asm_extra.z64')==result['rom_sha256'].lower()
    assert sha(dest/'symbols.log')==result['symbols_sha256'].lower()
    result.update(rom_sha256=result['rom_sha256'].lower(),symbols_sha256=result['symbols_sha256'].lower(),
                  packages={'BORIS':result['fighter_id']})
    save(dest/'build.json',result)
    print(result['fighter_id'],result['rom_sha256'],read(dest/'sram-layout.json')['profile'])


def verify(pkg):
    # Keep verification on the same immutable capture as the assembler.
    # A failing check must not prevent other independent diagnostics.
    failures=[]
    for script,key in [('checks','contacts'),('checks','selector'),('checks','interpreter'),
                       ('match','sweep'),('match','slap'),('match','jab'),('match','rise')]:
        print('Checking',key,flush=True)
        with (pkg.parent/(key+'.log')).open('ab') as log:
            result=subprocess.run([sys.executable,'-B','-u',HERE/(script+'.py'),pkg.parent.name,key],
                                  cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=700)
        if result.returncode:failures.append(key)
    if failures:raise RuntimeError(failures)


def retune(pkg,source):
    # The animation keys did not change. Reopen the saved scene with the
    # updated contact configuration, then export the full matched set again.
    shutil.copytree(source,pkg)
    configure(pkg)
    assert sha(pkg/'animation_sources.json')==sha(source/'animation_sources.json')
    export(pkg)
    finish(pkg)
    delta=[p for p,v in read(pkg.parent/'sources.json').items() if read(source.parent/'sources.json')[p]!=v]
    assert sorted(delta)==['melee.json','melee_data.asm'],delta


if __name__=='__main__':
    build.b.lease()
    pkg=D/sys.argv[1]/'Boris'
    for step in sys.argv[2:]:
        if step=='finish':finish(pkg)
        elif step.startswith('retune='):retune(pkg,D/step.split('=')[1]/'Boris')
        elif step=='review':
            subprocess.run([sys.executable,'-B',HERE/'review.py',pkg.parent.name],check=True,timeout=180)
        elif step=='stage':stage(D/'scoped')
        elif step=='compile':compile_scoped(D/'scoped',pkg)
        elif step=='build':
            compile_scoped(D/'scoped',pkg)
            verify(pkg)
            from qualify import collect
            collect(pkg.parent)
        elif step=='verify':verify(pkg)
        else:raise ValueError(step)
