"""Collect scoped evidence and offer one verified local ROM. Never promote the roster."""
from pathlib import Path
from package import D,ROOT,BASE,read,save,sha
from checkpoint import freeze,restore,STORE
import sys,os,shutil,subprocess


def collect(folder):
    c=folder/'candidate'
    rom=c/'ssb64asm_extra.z64'
    info=read(c/'build.json')
    digest=sha(rom)
    assert info['rom_sha256']==digest and info['symbols_sha256']==sha(c/'symbols.log')
    log=(c/'output.log').read_text(errors='replace')
    assert 'Added Character: BORIS' in log and 'BORIS ID: '+info['fighter_id'] in log
    save_profile=read(c/'sram-layout.json')
    assert save_profile['profile']=='legacy32'
    assert save_profile['identity_subject']['ordered_extra_roster']==['Boris']
    assert sha(ROOT/'src/InputDelay.asm')==sha(ROOT/'smashremix/src/InputDelay.asm')==sha(D/'scoped/workspace/src/InputDelay.asm')
    files=read(folder/'sources.json')
    for path,h in info['package_sha256'].items():
        assert h.lower()==files[path.replace(chr(92),'/')],path
    orig=read(BASE/'candidate/qualification.json')
    assert orig['passed'] and sha(ROOT/'Playtest'/orig['release'])==orig['rom']
    export=read(folder/'export.json')
    report=read(Path(export['exporter_report']))
    changed=[a for a in report['animations'].values() if a['action'].startswith('STRIKE_')]
    assert len(changed)==28
    assert all(a['sha256']==files['animations/'+a['action'].removeprefix('STRIKE_')+'.bin'] for a in changed)
    assert report['source_blend_sha256']==files['boris.blend']
    checks={}
    for name in ['contacts','selector','interpreter','sweep','slap','jab','rise']:
        record=read(c/(name+'.json'))
        assert record['rom']==digest
        checks[name]=sha(c/(name+'.json'))
        if name=='contacts':assert not record['misses']
        elif name=='selector':assert record['wrap'] and record['interruption'] and record['selections']==11
        elif name=='interpreter':assert record['slots']==34 and record['rapid_cycles']==3
        else:assert record['passed']
    if not STORE.exists():freeze(folder)
    assert read(STORE/'sources.json')==files
    if not (D/'reopened').exists():restore(D/'reopened')
    assert all(sha(D/'reopened/Boris'/k)==v for k,v in files.items())
    # The legacy display audit imports its fixture as a top-level module.
    env=dict(os.environ, PYTHONPATH=os.pathsep.join(str(ROOT/p) for p in ('tests','scripts')))
    # Exercise the new optional output, its rejection cases and rollback
    # explicitly in test_boris_strikes. Keep the legacy binding and install
    # smoke tests here, independent of the full disk fault injection suite.
    if (c/'tests.log').exists():
        shutil.copyfile(c/'tests.log', c/('tests-'+str((c/'tests.log').stat().st_mtime_ns)+'.log'))
    with (c/'tests.log').open('w') as log:
        subprocess.run([sys.executable,'-B','-m','unittest','-v','tests.test_boris_strikes',
                        'tests.test_boris_melee_export','tests.test_boris_weapons_export',
                        'tests.test_humanoid_pipeline.BindingTests',
                        'tests.test_humanoid_pipeline.StagedOutputTests.test_complete_matched_asset_stage_installs',
                        'tests.test_humanoid_pipeline.StagedOutputTests.test_preparation_failure_never_replaces_package_files',
                        'tests.test_humanoid_pipeline.StagedOutputTests.test_failed_recovery_retains_backups_and_original_exception'],
                       cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=600)
    name='BORIS-STRIKES-'+folder.name[1:].zfill(2)+'-SRAM32.z64'
    release=folder/name
    if not release.exists():
        temp=release.with_suffix('.partial')
        assert not temp.exists()
        shutil.copyfile(rom,temp)
        assert sha(temp)==digest
        temp.rename(release)
    assert sha(release)==digest
    save(folder/'receipt.json',dict(rom=digest,release=name,id=info['fighter_id'],profile='SRAM32',
        roster=['Boris'],compared_with=orig['rom'],source=sha(folder/'sources.json'),
        compiled_checks=checks,tests=sha(c/'tests.log'),viewer=sha(folder/'index.html'),
        samples=sum(a['samples'] for a in changed),scoped_offline_checks=True,
        project64=None,n64=None))
    print(release,digest)


if __name__=='__main__':
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    collect(D/sys.argv[1])
