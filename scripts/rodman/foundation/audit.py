"""Check P-series compiled resources, native allocation and the new motion joins."""
import base64
import json
import os
from pathlib import Path
import re
import sys
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human')]
from check import sha, write, audit, CssRom, symbols, compiled_file_table, heap
from tests.css_native_files import NativePreviewFiles
from smashremix_extra.image_appender import get_image_data, rgba5551, interleave

D=ROOT/'artifacts/rodman/foundation'
BASE=ROOT/'extra_characters/Rodman'
def read(p):return json.loads(p.read_bytes())

def joins(dest):
    checks=read(dest/'motion.json')
    data=read(dest/'actors.json')['actors'][1]['clips']
    clips={k:np.frombuffer(base64.b64decode(c['world']),dtype='<f4').reshape(c['n'],25,3,4)
           for k,c in data.items()}
    names={'IDLE','MENU_WAIT','MENU_SELECTED','CROUCH','CROUCH_IDLE','CROUCH_END','TURN',
           'WALK_SLOW','WALK_MEDIUM','WALK_FAST'}
    edges=[('IDLE','CROUCH'),('CROUCH','CROUCH_IDLE'),('CROUCH_IDLE','CROUCH_END'),
           ('CROUCH_END','IDLE'),('IDLE','TURN'),('TURN','IDLE'),
           ('MENU_WAIT','MENU_SELECTED'),('MENU_SELECTED','MENU_WAIT')]
    for k in sorted(names):
        if checks[k]['loop']:edges.append((k,k))
        assert max(abs(x) for x in checks[k]['ground'])<1 and checks[k]['max_step']<40,k
    for a,b in edges:
        assert np.array_equal(clips[a][-1],clips[b][0]),(a,b,np.abs(clips[a][-1]-clips[b][0]).max())
    return dict(equal_endpoints=edges,ground_envelope={k:checks[k]['ground'] for k in sorted(names)})

def constants(path):
    return {k:int(n,16) for k,n in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',path.read_text())}

def preview(rom,labels,ident):
    """Run native preview relocation on both ports with a large stock opponent."""
    records=[]
    for order in ((2,ident),(ident,2)):
        files=NativePreviewFiles(rom,labels)
        files.initialize()
        cpu=files.cpu
        def roots(who):
            struct=cpu.read(0x80116E10+who*4)
            return files.main(who),cpu.read(cpu.read(struct+0x34))
        retained={}
        for port,who in enumerate(order):
            assert files.load(who,port)
            retained[who]=roots(who)
            assert all(roots(owner)==pair for owner,pair in retained.items())
            assert not cpu.read(labels['CharacterSelect.dynamic_css.alt_heap_pointer'])
        cpu.run(labels['CharacterSelect.get_heap_slot_for_char_id_'],a0=ident,limit=30000)
        slot=cpu.r[2]
        assert slot in range(6)
        hp=cpu.read(labels['CharacterSelect.dynamic_css.heap_slot_0']+16*slot)
        start,end,used=(cpu.read(hp+off) for off in (4,8,12))
        assert all(start<=ptr<end for ptr in retained[ident]) and used<=end
        records.append(dict(order=order,slot=slot,free_bytes=end-used,roots=retained))
    return records

def check(v):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    dest=D/v
    info=read(dest/'build.json')
    pkg=dest/'Rodman'
    path=dest/info['rom']
    sym=dest/'logfile.log'
    assert sha(path)==info['rom_sha256'] and sha(sym)==info['symbols_sha256']
    assert {p.relative_to(pkg).as_posix():sha(p) for p in pkg.rglob('*') if p.is_file()}==read(dest/'sources.json')
    write(dest/'boot.json',audit(path,sym))
    rom=CssRom(path)
    labels=symbols(sym)
    table=compiled_file_table(rom)
    files=constants(dest/'File.asm')
    base=labels['Character.RODMAN_character_struct']
    ident=rom.fighter_id(base)
    assert ident==int(info['id'],16)
    assert rom.word(labels['CharacterSelect.selection_action_table']+ident*4)==0x10004
    layout=read(dest/'sram-layout.json')
    assert layout['profile']=='legacy32' and layout['identity_subject']['ordered_extra_roster']==['Rodman']
    print('Boot, fighter and selection action',info['id'],layout['profile'])
    def binary(i):return bytes(table[i].extract('data'))
    for f,idx in [('main.bin',rom.word(base)),('character.bin',rom.word(base+12)),
                  ('basketball.bin',files['RODMAN_FILE_BASKETBALL'])]:
        expected=(dest/'processed'/f).read_bytes()
        assert binary(idx)==expected,(f,idx)
    atlas=binary(0xA05)
    addr=labels['CharacterSelect.portrait_offset_by_character_table']
    ref=rom.word(addr+4*ident)
    pix,w,h=get_image_data(pkg/'portrait.png')
    payload=rgba5551(pix)
    interleave(payload,h)
    assert (w,h)==(32,32) and ref!=rom.word(addr)
    assert atlas[ref-0x810:ref-0x10]==payload,(hex(ref),atlas.find(payload))
    print('Model, main, basketball and portrait',hex(ref))
    attr=rom.word(base+0x60)
    original=read(BASE/'profile.json')['engine']['attribute_offset']
    assert binary(rom.word(base))[attr+0x20:attr+0x74]==(BASE/'main.bin').read_bytes()[original+0x20:original+0x74]
    print('Movement and weight unchanged')
    selections=preview(rom,labels,ident)
    print('Selection order and slot fit',selections)
    slots=read(pkg/'animation_sources.json')['bindings']
    kept=[]
    for slot in slots:
        rel='animations/'+slot+'.bin'
        b=(pkg/rel).read_bytes()
        raw=binary(files['RODMAN_ANIM_'+slot])
        assert raw[:len(b)]==b and len(raw)-len(b)<16,slot
        if slot!='IDLE' and (BASE/rel).exists():
            assert b==(BASE/rel).read_bytes()
            kept.append(slot)
    assert len(kept)==11 and len(slots)==21
    for f in ['basketball.bin','RodmanBasketball.asm','RodmanKit.asm','kit_data.asm','config.yaml','profile.json']:
        assert sha(pkg/f)==sha(BASE/f),f
    common=constants(dest/'Action.asm')
    routes=[]
    pat=r'Character.edit_(menu_)?action_parameters\(RODMAN,\s*([\w.]+),\s*File\.RODMAN_ANIM_(\w+),\s*([^,]+),\s*(0x\w+)\)'
    for menu,token,slot,command,flag in re.findall(pat,(pkg/'main.asm').read_text()):
        action=common[token[7:]] if token.startswith('Action.') else int(token,0)
        if menu:
            row=rom.word(base+0x68)+12*action
        else:
            rec=0x80128DD8+action*20 if action<0xdc else labels['Character.RODMAN_action_array']+20*(action-0xdc)
            row=rom.word(base+0x64)+12*(rom.word(rec)>>22)
        assert rom.word(row)==files['RODMAN_ANIM_'+slot],(token,slot,hex(rom.word(row)))
        assert rom.word(row+8)==int(flag,16),(slot,flag)
        if command!='-1':
            assert rom.word(row+4) in [v for k,v in labels.items() if k==command or k.endswith('.'+command)],(token,command)
        routes.append((token,slot,command,flag,hex(row)))
    assert {r[1] for r in routes}==set(slots) and len(routes)==27
    assert ('4','MENU_SELECTED') in [r[:2] for r in routes]
    print('All',len(routes),'routes,',len(slots),'clips and',len(kept),'retained actions')
    checks=joins(dest)
    print('Identical joins',len(checks['equal_endpoints']))
    # Reuse the allocation harness for this fighter's compiled struct.
    subject=dict(labels,**{'Character.SCORPION_character_struct':base})
    with patch.object(heap,'symbols',return_value=subject),patch.object(heap,'SSBtbl',SimpleNamespace(fromROM=lambda _:table)):
        mem=heap.verify(path,sym)
    assert int(mem['fighter_id'],16)==ident
    mem['schema']='rodman-motion-heap-v1'
    write(dest/'heap.json',mem)
    print('Motion and menu banks',mem['complete_motion_heap_bytes'],mem['menu_and_motion_heap_bytes'])
    write(dest/'checks.json',dict(build=info,portrait=hex(ref),two_port_selection=selections,
                                  routes=routes,unchanged=kept,**checks))

if __name__=='__main__':check(sys.argv[1])
