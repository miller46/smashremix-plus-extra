"""Collect evidence only from a completed Cartman run and its offline match."""
import json
import os
import re
import subprocess
import sys
from source import ROOT, WORK, PKG, sha, write


def collect(version):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    assert re.fullmatch('C[0-9]+[a-z]?',version)
    folder=WORK/version
    dest=folder/'candidate'
    def read(k):
        return json.loads((dest/(k+'.json')).read_bytes())

    build=read('build')
    digest=build['sha256']
    assert sha(dest/build['rom'])==read('boot')['rom_sha256']==read('Cartman-heap')['rom_sha256']==digest
    assert sha(dest/'logfile.log')==build['symbols']==read('boot')['symbols_sha256']
    assert sha(PKG/'manifest.json')==sha(folder/'package/manifest.json')==build['package']
    assert read('boot')['offline_boot_checks_passed']
    assert sha(ROOT/'src/InputDelay.asm')==build['input_delay']
    layout=read('sram-layout')
    assert layout['identity_subject']['ordered_extra_roster']==['Cartman']
    checks={}
    for test,fields in [('pair',['Mario','Kirby']),('spin',['Mario','Kirby','rise','travel']),
                        ('kick',['Donkey','other_size']),('seat',['front','rear','other_size']),
                        ('battle',['Mario','grown_baton','rise']),('throws',['passed'])]:
        if (dest/(test+'.json')).exists():
            data=read(test)
            assert data['sha256']==digest
            checks[test]={k:data[k] for k in fields}
    assert checks,'Run a Dream Land replay first'
    motion=json.loads((folder/'continuity.json').read_bytes())
    routes=read('routes')['Cartman']
    assert len(routes['actions'])==76 and len(motion['clips'])==62
    assert all(x==0 for x in motion['raw_joint_gap'].values())
    grown=read('growth')
    assert grown['revive'] and grown['top_and_ecb'] and grown['foreign_sizes']
    assert grown['samples'][-1]==[1.875,1,1.25,1]
    inherited=read('inherited')
    subprocess.run([sys.executable,'-B','-m','unittest','-v','tests.test_cartman_package'],cwd=ROOT,check=True)
    subprocess.run(['node',str(ROOT/'scripts/cartman/test_viewer.cjs'),str(folder)],cwd=ROOT,check=True)
    report=dict(**build,save=layout['profile'],bytes=(dest/build['rom']).stat().st_size,
                offline_boot_audit=True,heap_bytes=read('Cartman-heap')['complete_motion_heap_bytes'],
                clips=len(motion['clips']),joins=motion['raw_joint_gap'],bindings=len(routes['actions']),
                compiled={k:len(read(k)) for k in ('contacts','costumes','props','expressions','specials','paired','release')},
                grip_samples=sum(v['ticks'] for v in read('paired')),hold_exits=len(routes['hold']['cases']),
                inherited_reconstructed=sum('frames' in v for v in inherited.values()),
                inherited_unresolved=[k for k,v in inherited.items() if 'frames' not in v],
                growth=grown,dream_land=checks,preview_controls=True,package_tests=True,
                live_project64='pending',hardware='pending')
    write(dest/'receipt.json',report)
    print('Receipt',digest,checks)


if __name__=='__main__':
    collect(sys.argv[1])
