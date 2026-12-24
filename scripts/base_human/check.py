"""Verify every shared animation in the actual ROM and execute compiled hold exits."""
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import patch

from build import sha,write
from seed import BASE,ROOT
sys.path[:0] = [str(ROOT),str(ROOT/'tests'),str(ROOT/'scripts')]
from tests.blitz_mips import symbols
from tests.css_native_files import compiled_file_table
from tests.test_css_preview_runtime import CssRom
from scripts.blitz.boot_check import audit
from scripts.audit_grab_wait import Capture,probe
from scripts.scorpion import verify_motion_heap as heap


def verify(out,version):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    dest = out/version
    info = json.loads((dest/'build.json').read_bytes())
    path = dest/info['rom']
    sym = dest/'logfile.log'
    assert sha(path)==info['sha256']
    write(dest/'boot.json',audit(path,sym))
    rom = CssRom(path)
    labels = symbols(sym)
    table = compiled_file_table(rom)
    files = {k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',(dest/'File.asm').read_text())}
    common = {k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',(out/'workspace/src/Action.asm').read_text())}
    rows = {}
    signatures = {}
    people = json.loads((BASE/'people.json').read_bytes())
    if '--paired' in sys.argv:
        from throws import test_release
        pairs = test_release(path,labels,table,people,json.loads((BASE/'profile.json').read_bytes()),
                             paired=True,preview=(out,dest))
        write(dest/'paired.json',pairs)
        print(len(pairs),'paired sequences',sum(v['ticks'] for v in pairs),'attachment samples')
        return
    for name,ident in info['ids'].items():
        key = name.upper()
        fighter = int(ident,16)
        package = out/'fighters'/name
        assert sha(package/'manifest.json')==info['packages'][name]
        manifest = json.loads((package/'manifest.json').read_bytes())
        assert sha(BASE/'motions.blend')==manifest['library']
        assert all(sha(package/f)==h for f,h in manifest['files'].items())
        base = labels['Character.'+key+'_character_struct']
        assert rom.fighter_id(base)==fighter
        assert rom.word(labels['CharacterSelect.selection_action_table']+fighter*4)==0x10004
        for filename,offset in [('main.bin',0),('character.bin',12)]:
            binary = bytes(table[rom.word(base+offset)].extract('data'))
            assert binary==(out/'workspace/build/extra_characters'/name/filename).read_bytes(),filename
            if not offset:
                attrs = rom.word(base+0x60)
                size = struct.unpack_from('>f',binary,attrs)[0]
                assert abs(size-people[name]['scale'])<1e-5
                weight = struct.unpack_from('>f',binary,attrs+0x68)[0]
        clips = json.loads((package/'animation_sources.json').read_bytes())
        for slot,binding in clips.items():
            file_id = files[key+'_ANIM_'+slot]
            assert bytes(table[file_id].extract('data'))==(package/'animations'/(slot+'.bin')).read_bytes()
            signatures.setdefault(slot,set()).add(binding['sha256'])
        matches = []
        pattern = (r'Character.edit_(menu_)?action_parameters\('+key+
                   r',\s*([\w.]+),\s*File\.'+key+r'_ANIM_(\w+),\s*([^,]+),\s*(0x\w+)\)')
        for asm in package.glob('*.asm'):
            for menu,token,slot,command,flag in re.findall(pattern,asm.read_text()):
                action = common[token[7:]] if token.startswith('Action.') else int(token,0)
                if menu:
                    row = rom.word(base+0x68)+12*action
                else:
                    record = (0x80128DD8+20*action if action<0xdc else
                              labels['Character.'+key+'_action_array']+20*(action-0xdc))
                    index = rom.word(record)>>22
                    row = rom.word(base+0x64)+12*index
                assert rom.word(row)==files[key+'_ANIM_'+slot],(name,token,slot,hex(row),hex(rom.word(row)))
                assert rom.word(row+8)==int(flag,16),(slot,flag)
                if command!='-1':
                    candidates = [v for k,v in labels.items() if k.endswith('.'+command) or k==command]
                    assert candidates==[rom.word(row+4)],(command,candidates,hex(rom.word(row+4)))
                matches.append([token,slot,hex(row)])
        assert set(clips)=={m[1] for m in matches},set(clips)-{m[1] for m in matches}
        hold = probe(Capture(path,rom.source),labels,fighter)
        assert not hold['recursive'] and hold['exit']=='0x0'
        assert int(hold['input'],16)==labels[name+'.'+name+'Grabs.wait_interrupt_']
        for case,requests in hold['cases'].items():
            assert len(requests)==1 and int(requests[0][0],16)==(170 if case.endswith('back') else 169)
        print(name,ident,len(matches),'compiled routes',len(hold['cases']),'hold exits',flush=True)
        rows[name] = dict(id=ident,scale=size,weight=weight,actions=matches,hold=hold)
    assert len({row['weight'] for row in rows.values()})==1
    assert {s for s,v in signatures.items() if len(v)>1}=={'TAUNT'}
    write(dest/'routes.json',rows)
    from throws import test_release
    throws = test_release(path,labels,table,people,json.loads((BASE/'profile.json').read_bytes()))
    write(dest/'release.json',throws)
    print(len(throws),'release and repeat-grab checks',flush=True)
    layout = json.loads((dest/'sram-layout.json').read_bytes())
    assert layout['profile']=='banked96' and layout['identity_subject']['ordered_extra_roster']==sorted(people)
    with (dest/'save.log').open('wb') as log:
        subprocess.run([sys.executable,'-m','unittest','-v','tests.test_sram96_runtime'],
                       env=dict(os.environ,SRAM96_TEST_ROM=str(path.resolve()),
                                SRAM96_TEST_SYMBOLS=str(sym.resolve())), check=True,
                       cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=240)
    assert (dest/'save.log').read_text().count(' ... ok')==8
    print('Eight compiled SRAM96 checks passed',flush=True)
    # The normal SSB reader recognises only legacy ROM headers. Use the same
    # explicit banked96 file inventory verified above for the allocation probe.
    assert rom.source==0x02C00000
    for name,row in rows.items():
        # Reuse the repository's native allocation probe with this fighter's real struct.
        subject = dict(labels,**{'Character.SCORPION_character_struct':labels['Character.'+name.upper()+'_character_struct']})
        with patch.object(heap,'symbols',return_value=subject), patch.object(
                heap,'SSBtbl',SimpleNamespace(fromROM=lambda _:table)):
            memory = heap.verify(path,sym)
        assert int(memory['fighter_id'],16)==int(row['id'],16)
        memory['schema']='base-human-native-allocation-v1'
        write(dest/(name+'-heap.json'),memory)
        print(name,'allocation',memory['complete_motion_heap_bytes'],flush=True)


if __name__=='__main__':
    verify(Path(sys.argv[1]),sys.argv[2])
