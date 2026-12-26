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
    info=read(dest/'Rodman/court.json') if (dest/'Rodman/court.json').exists() else {}
    new=info.get('phase')==6
    checks=read(dest/'motion.json')
    data=read(dest/'actors.json')['actors'][1]['clips']
    clips={k:np.frombuffer(base64.b64decode(c['world']),dtype='<f4').reshape(c['n'],25,3,4)
           for k,c in data.items()}
    names={'IDLE','MENU_WAIT','MENU_SELECTED','CROUCH','CROUCH_IDLE','CROUCH_END','TURN',
           'WALK_SLOW','WALK_MEDIUM','WALK_FAST'}
    edges=[('IDLE','CROUCH'),('CROUCH','CROUCH_IDLE'),('CROUCH_IDLE','CROUCH_END'),
           ('CROUCH_END','IDLE'),('IDLE','TURN'),('TURN','IDLE'),
           ('MENU_WAIT','MENU_SELECTED'),('MENU_SELECTED','MENU_WAIT')]
    if (dest/'Rodman/rebound.asm').exists():
        edges.extend([('IDLE','PASS_GROUND'),('PASS_GROUND','IDLE'),('IDLE','DUNK_GROUND'),
                      ('DUNK_GROUND','FALL_SPECIAL'),('DUNK_AIR','FALL_SPECIAL'),
                      ('LANDING_SPECIAL','IDLE')])
        for k in ('PASS_GROUND','LANDING_SPECIAL'):
            assert max(abs(x) for x in checks[k]['ground'])<1
        grip=np.array([*info.get('grip',[-5,-35,-11]),1])
        contact={}
        for k in ['DUNK_GROUND','DUNK_AIR','PASS_GROUND','PASS_AIR']:
            m=clips[k]
            hand=m[:,12]@grip
            other=np.linalg.norm(m[:,6,:,3]-hand,axis=1)
            if k.startswith('DUNK'):
                peak=int(hand[:20,1].argmax())
                assert peak in (16,17,18) and hand[peak,1]-hand[20,1]>140
                assert hand[20,2]-hand[peak,2]>180 and hand[19,1]>hand[20,1]
                contact[k]=dict(peak=peak,release=20,drop=float(hand[peak,1]-hand[20,1]))
            else:
                lo,hi=(59,76) if new else (32,41)
                assert np.all((other[5:12]>lo)&(other[5:12]<hi)),(k,other[5:12])
                assert abs(hand[12,0])<6 and hand[12,2]-hand[8,2]>120
                contact[k]=dict(support_distance=other[5:12].tolist(),release=12)
        if new:
            packed=(dest/'Rodman/basketball.bin').read_bytes()
            base=-int.from_bytes(packed[0x20:0x22],'big',signed=True)
            assert base==75
            for k in ['BOXOUT_GROUND','BOXOUT_AIR']:
                m=clips[k]
                ball=m[:,12]@grip
                hand=float(np.linalg.norm(m[16,6,:,3]-ball[16]))
                assert ball[2:19,1].argmin()+2==16 and abs(ball[16,1]-base)<2
                assert 65<hand<75 and ball[10,1]-ball[16,1]>600
                contact[k]=dict(floor=base,impact=ball[16].tolist(),other_wrist=hand)
        write(dest/'grip.json',contact)
    standard=len(edges)
    if (dest/'Rodman/court.json').exists():
        edges.extend([('IDLE','DASH'),('DASH','RUN'),('RUN','RUN_BRAKE'),('RUN_BRAKE','IDLE'),
                      ('RUN','RUN_TURN'),('RUN_TURN','RUN'),('LANDING_HEAVY','IDLE'),('LANDING_LIGHT','IDLE')])
        for side in 'FB':
            edges.extend([('JUMP_SQUAT','JUMP_'+side),('JUMP_'+side,'FALL'),
                          ('FALL','AIR_JUMP_'+side),('AIR_JUMP_'+side,'FALL_AERIAL')])
        edges.extend((k,k) for k,v in checks.items() if v['loop'] and k not in names)
        if 'GRAB' in clips:
            for k in ('THROW_F','THROW_B'):
                edges.extend([('GRAB_PULL',k),(k,'IDLE')])
            for k in ('NAIR','FAIR','BAIR','UAIR','DAIR'):
                edges.extend([('FALL',k),(k,'FALL'),('LANDING_'+k,'IDLE')])
        if 'TAUNT' in clips:
            edges.extend([('IDLE','TAUNT'),('TAUNT','IDLE'),('ENTRY_START','ENTRY_END'),('ENTRY_END','IDLE')])
    if new:
        for k in ('JAB_1','JAB_2','JAB_3','BOXOUT_GROUND'):
            edges.extend([('IDLE',k),(k,'IDLE')])
        edges.extend([('FALL','BOXOUT_AIR'),('FALL','PASS_AIR'),('FALL','DUNK_AIR'),
                      ('PASS_AIR','FALL'),('BOXOUT_AIR','IDLE')])
    for k in sorted(names):
        if checks[k]['loop']:edges.append((k,k))
        assert max(abs(x) for x in checks[k]['ground'])<1 and checks[k]['max_step']<40,k
    exact=[];rounded=[]
    for i,(a,b) in enumerate(edges):
        delta=np.abs(clips[a][-1]-clips[b][0])
        if not delta.any():
            exact.append((a,b))
        else:
            # Alternate Euler wraps can differ by one packed angle unit.
            # The revised dunk and landing now traverse a different Euler wrap too.
            revised=new and a in ('DUNK_GROUND','DUNK_AIR','LANDING_SPECIAL')
            assert (i>=standard or revised) and a!=b and delta[:,:,:3].max()<.004 and delta[:,:,3].max()<.5,(a,b,delta.max())
            rounded.append((a,b,float(delta.max())))
    return dict(equal_endpoints=exact,subunit_endpoints=rounded,ground_envelope={k:checks[k]['ground'] for k in sorted(names)})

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
    shooting=(pkg/'rebound.asm').exists()
    finish=read(pkg/'court.json') if (pkg/'court.json').exists() else None
    control=ROOT/'extra_characters/_RodmanFoundation/Rodman' if shooting else BASE
    changed={'DUNK_GROUND','DUNK_AIR','PASS_GROUND','PASS_AIR','LANDING_SPECIAL'} if shooting else {'IDLE'}
    if finish:
        control=ROOT/'extra_characters/_RodmanRebound/Rodman'
        changed=set()
    new=finish and finish['phase']==6
    if new:
        control=ROOT/'extra_characters/_RodmanFinal/Rodman'
        changed=set(finish['changed'])
        assert changed and changed<=slots.keys()
    for slot in slots:
        rel='animations/'+slot+'.bin'
        b=(pkg/rel).read_bytes()
        raw=binary(files['RODMAN_ANIM_'+slot])
        assert raw[:len(b)]==b and len(raw)-len(b)<16,slot
        if slot in changed:
            assert b!=(control/rel).read_bytes(),slot
        elif (control/rel).exists():
            assert b==(control/rel).read_bytes()
            kept.append(slot)
    assert len(kept)==(80-len(changed) if new else 21 if finish else 16 if shooting else 11)
    assert len(slots)==(finish['bindings'] if finish else 21)
    same=['basketball.bin','RodmanKit.asm','kit_data.asm','config.yaml','profile.json']
    if new:
        same=['main.bin','profile.json','RodmanBasketball.asm','rebound.asm','portrait.png','grabs_data.asm']
        for filename in ['kit_data.asm','RodmanKit.asm','character.bin','basketball.bin','moves_data.asm',
                         'nameplate.png','nameplate_singleplayer.png','sounds/announcer.aifc']:
            assert sha(pkg/filename)!=sha(control/filename),filename
    elif finish:
        same+=['main.bin','moves_data.asm','portrait.png','rebound.asm','RodmanBasketball.asm']
        if finish['phase']<5:same.append('character.bin')
        else:same.remove('config.yaml')
    elif shooting:
        same+=['character.bin','main.bin','main.asm','moves_data.asm','portrait.png']
        code=(pkg/'RodmanBasketball.asm').read_text()
        assert code.count('dw ball_main_,dunk_map_,')==1
        clean=code.replace('dw ball_main_,dunk_map_,','dw ball_main_,0x80167C04,')
        assert clean.replace('    include "./rebound.asm"\n','')==(control/'RodmanBasketball.asm').read_text()
    else:
        same.append('RodmanBasketball.asm')
    for f in same:
        assert sha(pkg/f)==sha(control/f),f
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
    assert {r[1] for r in routes}==set(slots) and len(routes)==(finish['routes'] if finish else 27)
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
