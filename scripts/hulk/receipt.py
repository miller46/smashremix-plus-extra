"""Check and bind one fighter-only release, its viewers and both Dream Land scenes."""
import json
import os
import re
import subprocess
import sys
from source import PKG, WORK, ROOT, sha, write


def check_audio(stage,build):
    """Confirm the sample data in the ROM and the cue IDs in both scripts."""
    import struct
    dest=stage/'candidate'
    rom=(dest/build['rom']).read_bytes()
    log=(dest/'output.log').read_text(errors='replace')
    ids={name:int(code,16) for name,code in re.findall(
         r'Added .*/Hulk/sounds/(\w+)\s+FGM_ID: (0x\w+)',log)}
    records=json.loads((stage/'package/audio.json').read_bytes())
    assert set(records)==set(ids)
    packed={}
    for name,code in ids.items():
        file=stage/'package/sounds'/(name+'.aifc')
        assert sha(file)==records[name]['sha256']
        data=file.read_bytes()
        # FGM.asm copies the codebook and non-looping ADPCM frames separately.
        size=struct.unpack_from('>I',data,0xf4)[0]-8
        samples=data[0x100:0x100+size]
        assert size==len(samples)>0 and data[0x70:0xf0] in rom
        offset=rom.index(samples)
        packed[name]=dict(fgm=hex(code),offset=hex(offset),bytes=size)
    for key in ('NSP_GROUND','NSP_AIR'):
        events=json.loads((dest/(key+'.json')).read_bytes())['events']
        assert events[1:3]==[[4,18,ids['effort']],[16,14,ids['clap']]]
    write(dest/'sounds.json',packed)
    return ids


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
    air=read('air')
    assert air['sha256']==digest
    for port in (0,2):
        assert any(row[port]['action']=='0xe5' and row[port]['flag'] and row[port]['t']==16
                   for row in air['rows'])
        assert air['rows'][-1][port]['action']=='0xa'
    assert len(read('thunderclap')['switches'])==10
    ids=check_audio(stage,build)
    for scene,ports,action in [(match,(0,),'0xe4'),(air,(0,2),'0xe5')]:
        for port in ports:
            sequence=[row[port] for row in scene['rows'] if row[port]['action']==action]
            assert all(bool(row['flag'])==(4<=row['t']<34) for row in sequence)
            assert any(row['t']==16 for row in sequence)
        hits=[tick for tick,code in scene['sounds'] if int(code,16)==ids['clap']]
        assert len(hits)==len(ports),hits
        for tick,port in zip(hits,ports):
            assert scene['rows'][tick if scene is match else tick-1][port]['t']==16
    from viewer_hulk import thunder
    thunder(stage)
    derived={p.name:sha(p) for p in sorted(dest.glob('*.json')) if p.name!='receipt.json'}
    views={k:sha(stage/k) for k in ('index.html','reactions.html','grip.gif','reel.gif','menu.png','fit.png','lineup.png',
                                    'thunderclap.html','NSP_GROUND.png','NSP_AIR.png')}
    write(dest/'receipt.json',dict(**build,save='SRAM32',extras=['Hulk'],checks=derived,previews=views,
        native_attachment_samples=sum(p['ticks'] for p in paired),native_checks=['specials','throws','air'],
        package_tests=tests.stderr,viewer=preview.stdout,project64=None,n64=None))
    print('Checked',build['rom'],digest)


if __name__=='__main__':
    assert re.fullmatch('H[0-9]+[a-z]?',sys.argv[1])
    review(WORK/sys.argv[1])
