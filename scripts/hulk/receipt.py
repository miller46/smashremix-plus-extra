"""Check and bind one fighter-only release, its viewers and both Dream Land scenes."""
import json
import os
import re
import subprocess
import sys
from source import PKG, WORK, ROOT, sha, write


def review(stage):
    assert os.getenv('BLITZ_HEAVY_LOCK_HELD')=='1'
    dest=stage/'candidate'
    def read(name):
        return json.loads((dest/(name+'.json')).read_bytes())
    build=read('build')
    digest=sha(dest/build['rom'])
    assert digest==build['sha256']==read('boot')['rom_sha256']==read('Hulk-heap')['rom_sha256']
    assert sha(dest/'logfile.log')==build['symbols']
    assert sha(PKG/'manifest.json')==build['package']==sha(stage/'package/manifest.json')
    assert sha(ROOT/'src/InputDelay.asm')==build['input_delay']==sha(ROOT/'smashremix/src/InputDelay.asm')
    save=read('sram-layout')
    assert save['profile']=='legacy32' and save['identity_subject']['ordered_extra_roster']==['Hulk']
    assert read('boot')['offline_boot_checks_passed']
    assert read('routes')['Hulk']['id']==build['id']
    tests=subprocess.run([sys.executable,'-B','-m','unittest','-v','tests.test_hulk_package'],
                         capture_output=True,text=True,check=True,cwd=ROOT)
    print(tests.stderr,flush=True)
    preview=subprocess.run(['node',str(ROOT/'scripts/hulk/replay.js'),str(stage/'index.html'),
                            str(stage/'reactions.html')],capture_output=True,text=True,timeout=480)
    print(preview.stdout,preview.stderr[-1000:],flush=True)
    preview.check_returncode()
    (dest/'preview.log').write_text(preview.stdout)
    assert len(read('specials'))==12 and len(read('contacts'))==22 and len(read('costumes'))==8
    assert len(read('release'))==4 and len(read('grab'))==1
    paired=read('paired')+read('grip-scales')
    assert max(p['worst_error'] for p in paired)<.02
    match,holds=read('battle'),read('throws')
    assert match['sha256']==digest==holds['sha256'] and holds['passed']
    assert match['Mario']==16 and match['Kirby']==18 and match['rise']>750
    assert all(row['action']=='0xa' for row in match['rows'][-1][::2])
    derived={p.name:sha(p) for p in sorted(dest.glob('*.json')) if p.name!='receipt.json'}
    views={k:sha(stage/k) for k in ('index.html','reactions.html','grip.gif','reel.gif','menu.png','fit.png','lineup.png')}
    write(dest/'receipt.json',dict(**build,save='SRAM32',extras=['Hulk'],checks=derived,previews=views,
        native_attachment_samples=sum(p['ticks'] for p in paired),native_checks=['specials','throws'],
        package_tests=tests.stderr,viewer=preview.stdout,project64=None,n64=None))
    print('Checked',build['rom'],digest)


if __name__=='__main__':
    assert re.fullmatch('H[0-9]+[a-z]?',sys.argv[1])
    review(WORK/sys.argv[1])
