"""Run ROM-native tests against one private Mises build, independent of shared outputs."""
from stage import *
from review import read
from scripts.rodman.foundation.audit import preview,audit,CssRom,symbols,compiled_file_table,heap
from scripts.audit_grab_wait import Capture,probe
from throws import test_release
from test_mises_runtime import MisesRuntimeTests,CompiledRom,GOBJ,PLAYER,ATTR,SCRIPT,ATTACKS,STRIDE
from types import SimpleNamespace
from unittest.mock import patch
import struct

def callbacks(path,labels,base,ident,main):
    c=MisesRuntimeTests()
    c.rom=CompiledRom(path)
    c.labels=labels
    c.struct=base
    c.own_id=ident
    c.main=main
    c.attrs=c.rom.word(base+0x60)
    c.size=struct.unpack_from('>f',main,c.attrs)[0]
    c.test_owned_inputs_and_no_native_catch_callbacks()
    c.test_walkoff_during_up_startup_reconsumes_jumps_after_real_set_air()
    c.test_stale_or_foreign_callbacks_cannot_change_new_state()
    c.test_collision_routes_and_up_landing_keep_native_lifecycle()
    c.test_air_move_physics_runs_native_gravity_instead_of_freezing()
    c.test_actual_constructor_and_topn_scale_hooks_apply_default_once()
    for facing in (-1,1):
        for air in (False,True):
            side='air' if air else 'ground'
            addr=labels['Character.'+side+'_dsp.table']+ident*4
            assert c.rom.word(addr)==c.label('initial_dsp_'+side+'_')
            cpu=c.fixture(0xEE if air else 0xEB,facing,air)
            events=c.status_boundaries(cpu)
            cpu.run(c.label('initial_usp_'+side+'_'),a0=GOBJ)
            cpu.float_at(GOBJ+0x78,7)
            cpu.run(c.label('usp_main_'),a0=GOBJ)
            assert cpu.float_at(PLAYER+0x48)==14*facing and cpu.float_at(PLAYER+0x4C)==83
            assert cpu.read(PLAYER+0x148,1)==cpu.read(ATTR+0x64)
            cpu.float_at(PLAYER+0x4C,51)
            cpu.run(c.label('launch_'),a0=GOBJ)
            assert cpu.float_at(PLAYER+0x4C)==51
            cpu.float_at(GOBJ+0x78,38)
            cpu.run(c.label('usp_main_'),a0=GOBJ)
            assert events[-1][0]=='helpless' and abs(events[-1][1]-.76)<1e-5
            cpu=c.fixture(0xE7 if air else 0xE6,facing,air)
            events=c.status_boundaries(cpu)
            cpu.run(c.label('initial_dsp_'+side+'_'),a0=GOBJ)
            assert events[0][1]==(0xE7 if air else 0xE6)
            if air:
                cpu.float_at(PLAYER+0x4C,25)
                for t,y in [(11,0),(12,-61)]:
                    cpu.float_at(GOBJ+0x78,t)
                    cpu.run(c.label('physics_'),a0=GOBJ)
                    assert cpu.float_at(PLAYER+0x4C)==y,(t,cpu.float_at(PLAYER+0x4C))
                cpu.float_at(PLAYER+0x4C,12)
                cpu.run(c.label('physics_'),a0=GOBJ)
                assert 0<cpu.float_at(PLAYER+0x4C)<12
                cpu.run(c.label('nsp_land_'),a0=GOBJ)
                assert cpu.read(PLAYER+0x14C)==0 and cpu.read(PLAYER+0x24)==0xE7
            for tick in (41,43):
                cpu.float_at(GOBJ+0x78,tick)
                cpu.run(c.label('nsp_main_'),a0=GOBJ)
                assert (events[-1][0]=='wait/fall')==(tick==43),events
    return c

def constants(f):
    return {k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',f.read_text())}

def verify(out):
    pkg=out/'Mises'
    info=read(out/'build.json')
    path=out/info['rom']
    sym=out/'logfile.log'
    assert sha(path)==info['sha256'] and inputs(pkg)==info['files']
    layout=read(out/'sram-layout.json')
    assert layout['profile']=='legacy32' and layout['identity_subject']['ordered_extra_roster']==['Mises']
    write(out/'boot.json',audit(path,sym))
    rom=CssRom(path)
    labels=symbols(sym)
    table=compiled_file_table(rom)
    base=labels['Character.MISES_character_struct']
    ident=int(info['id'],16)
    assert rom.fighter_id(base)==ident and rom.word(labels['CharacterSelect.selection_action_table']+ident*4)==0x10004
    files=constants(out/'File.asm')
    common=constants(out/'Action.asm')
    for filename,offset in [('main.bin',0),('character.bin',12)]:
        binary=bytes(table[rom.word(base+offset)].extract('data'))
        assert binary==(out/'processed'/filename).read_bytes(),filename
        if not offset:main=binary
    clips=read(pkg/'animation_sources.json')
    for k in clips:
        assert bytes(table[files['MISES_ANIM_'+k]].extract('data'))==(pkg/'animations'/(k+'.bin')).read_bytes(),k
    matches=[]
    pattern=(r'Character.edit_(menu_)?action_parameters\(MISES,\s*([\w.]+),\s*File\.MISES_ANIM_(\w+),\s*([^,]+),\s*(0x\w+)\)')
    for asm in pkg.glob('*.asm'):
        for menu,token,slot,command,flag in re.findall(pattern,asm.read_text()):
            action=common[token[7:]] if token.startswith('Action.') else int(token,0)
            if menu:row=rom.word(base+0x68)+12*action
            else:
                record=0x80128DD8+20*action if action<0xdc else labels['Character.MISES_action_array']+20*(action-0xdc)
                row=rom.word(base+0x64)+12*(rom.word(record)>>22)
            assert rom.word(row)==files['MISES_ANIM_'+slot],(slot,token,hex(row),hex(rom.word(row)))
            assert rom.word(row+8)==int(flag,16),(slot,flag)
            if command!='-1':
                candidates=[v for k,v in labels.items() if k.endswith('.'+command) or k==command]
                assert candidates==[rom.word(row+4)],(command,candidates,hex(rom.word(row+4)))
            matches.append([token,slot,hex(row)])
    assert set(clips)=={m[1] for m in matches},set(clips)-{m[1] for m in matches}
    print(len(matches),'ROM routes and',len(clips),'exact clips')
    write(out/'routes.json',matches)
    c=callbacks(path,labels,base,ident,main)
    print('B callbacks, native kinetics and constructor scale passed')
    from contacts import suits,verify_contacts
    verify_contacts(out,rom,labels)
    suits(out,rom,labels,ident)
    write(out/'css.json',preview(rom,labels,ident))
    subject=dict(labels,**{'Character.SCORPION_character_struct':base})
    with patch.object(heap,'symbols',return_value=subject),patch.object(heap,'SSBtbl',SimpleNamespace(fromROM=lambda _:table)):
        memory=heap.verify(path,sym)
    assert int(memory['fighter_id'],16)==ident
    write(out/'heap.json',memory)
    print('CSS both orders and motion allocation',memory['complete_motion_heap_bytes'])
    hold=probe(Capture(path,rom.source),labels,ident)
    assert not hold['recursive'] and hold['exit']=='0x0'
    assert int(hold['input'],16)==labels['Mises.MisesGrabs.wait_interrupt_']
    for k,req in hold['cases'].items():
        assert len(req)==1 and int(req[0][0],16)==(170 if k.endswith('back') else 169)
    write(out/'hold.json',hold)
    import throws as fixtures
    from contacts import pair_view
    attach=fixtures.attach
    def with_partner(case,people):
        rows=attach(case,people)
        pair_view(out,case)
        return rows
    for paired in (False,True):
        with patch.object(fixtures,'attach',with_partner):
            throws=test_release(path,labels,table,{'Mises':{'scale':c.size}},read(pkg/'profile.json'),paired=paired)
        write(out/('paired.json' if paired else 'release.json'),throws)
        print(len(throws),'attachment sequences' if paired else 'release and regrab checks')
    print('PASS',info['sha256'])
if __name__=='__main__':
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    verify(HOME/sys.argv[1])
