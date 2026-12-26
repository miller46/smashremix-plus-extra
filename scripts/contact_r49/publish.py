"""Publish only if the exact candidate passed the roster and contact checks."""
import json
import subprocess
from pathlib import Path
import re
import shutil
import sys
from build import b, ROOT, BASE, W, OUT, DEST, ROM, R48, lease, read, write, digest, matched
from tests.test_css_preview_runtime import CssRom
from tests.css_native_files import compiled_file_table
from tests.blitz_mips import symbols
from pose import POSES
sys.path.insert(0,str(ROOT/'scripts/ssb64_model'))
import figatree as ft


def qualify():
    lease()
    b.delay()
    prior=read(BASE/'qualification.json')
    info=read(OUT/'build.json')
    sha=info['rom_sha256']
    assert digest(BASE/ROM)==prior['rom']==R48
    assert digest(OUT/ROM)==sha and sha!=R48
    assert digest(OUT/'symbols.log')==info['symbols_sha256']
    assert digest(OUT/'sources.json')==info['inputs_sha256']
    assert digest(OUT/'File.asm')==info['file_definitions_sha256']==digest(BASE/'File.asm')
    assert info['packages']==read(BASE/'build.json')['packages']
    assert prior['passed'] and prior['fighter_slots']==131 and len(prior['extras'])==34
    assert digest(OUT/'sram-layout.json')==digest(BASE/'sram-layout.json')
    for gate in prior['gates']:
        assert (OUT/(gate+'.ok')).read_text()==sha,gate
    assert read(OUT/'boot.json')['rom_sha256']==sha
    assert read(OUT/'boot.json')['offline_boot_checks_passed']
    assert read(OUT/'landing.json')['rom']==read(OUT/'sprites.json')['rom_sha256']==sha
    assert read(DEST/'after.json')['sha256']==read(DEST/'pressure.json')['sha256']==sha
    assert read(OUT/'queues.json')['sha256']==sha
    assert read(OUT/'matchup.json')['rom']==read(OUT/'release.json')['rom']==sha
    assert read(OUT/'ring.json')['rom']==sha
    assert read(OUT/'dispatch.json')['rom_sha256']==sha and not read(OUT/'dispatch.json')['affected']
    assert len(read(OUT/'dispatch.json')['slots'])==131
    assert len(read(OUT/'tag.json')['rows'])==7
    assert len(read(OUT/'ring.json')['rows'])==24
    reach=read(DEST/'Dragonite/reach.json')
    assert reach['sha256']==sha and all(row['fighters']==128 and not row['misses'] for row in reach['tests'].values())
    cases={}
    for key in ('up','jab1','jab2','throws','catch'):
        trace=read(OUT/('scene-'+key+'.json'))
        assert trace['rom']==sha and trace['passed']
        cases[key]=dict(roster=trace['roster'],ticks=len(trace['ticks']),
                        damage=[v['percent'] for v in trace['ticks'][-1]])
    assert read(DEST.parent/('audit-'+DEST.name+'.json'))['rom']==sha
    assert read(DEST.parent/'audit-landing-r48.json')['rom']==R48
    report=read(OUT/'comparison.json')
    assert report['rom']==sha and len(report['samples'])==6
    full=matched()
    sources=read(OUT/'sources.json')
    assert set(sources)==set(full)
    for n in sources:
        for k,v in b.inventory(W/'extra_characters'/n).items():
            assert sources[n][k]==v
    image=CssRom(OUT/ROM)
    table=compiled_file_table(image)
    files={k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',(OUT/'File.asm').read_text())}
    labels=symbols(OUT/'symbols.log')
    counts={}
    for n,poses in POSES.items():
        key=n.upper()
        base=labels['Character.'+key+'_character_struct']
        assert image.fighter_id(base)==int(info['packages'][key],16)
        pkg=W/'build/extra_characters'/n
        for offset,fn in ((0,'main.bin'),(12,'character.bin')):
            assert bytes(table[image.word(base+offset)].extract('data'))==(pkg/fn).read_bytes(),(n,fn)
        clips=list((pkg/'animations').glob('*.bin'))
        for path in clips:
            sym=key+'_ANIM_'+path.stem.upper()
            assert bytes(table[files[sym]].extract('data'))==path.read_bytes(),(n,path.name)
        counts[n]=len(clips)
        if n=='Boris':
            for action in (0xa6,0xa7,0xa9,0xaa):
                entry=image.word(base+0x64)+12*(image.word(0x80128dd8+20*action)>>22)
                assert image.word(entry+8)==0x10000001
                m=table[image.word(entry)]
                assert len(ft.pointer_array(bytes(m.extract('data')),m.tbl)[0])==26
    assert digest(OUT/ROM)==sha
    result=dict(passed=True,version='R49',rom=sha,release=b.RELEASE,parent=R48,
        fighter_slots=131,extras=prior['extras'],gates=prior['gates'],save_layout=prior['save_layout'],
        tag_team=7,dispatch_cases=524,scenes=cases,animations=counts,
        actions=report['actions'],changed=report['changed'],manual_emulator=None,manual_N64=None)
    write(OUT/'qualification.json',result)
    print(json.dumps(result['scenes']))
    return sha


def publish():
    sha=qualify()
    subprocess.run([sys.executable,'-B',Path(__file__).with_name('chart.py'),DEST.name],check=True,cwd=ROOT)
    dest=ROOT/'Playtest'/b.RELEASE
    temp=dest.with_suffix('.partial')
    assert not dest.exists() and not temp.exists()
    shutil.copyfile(OUT/ROM,temp)
    assert digest(temp)==read(OUT/'qualification.json')['rom']==sha
    temp.rename(dest)
    assert digest(dest)==sha
    print(dest,sha)


if __name__=='__main__':
    if '--landing' in sys.argv:
        lease()
        subprocess.run([sys.executable,'-B','-u',Path(__file__).with_name('build.py'),DEST.name,'landing'],cwd=ROOT,check=True)
    publish()
