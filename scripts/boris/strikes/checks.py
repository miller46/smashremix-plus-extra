"""Trace the new selector, contact windows and visible hands in the scoped ROM."""
from package import D,ROOT,BASE,sha,read,save
from types import SimpleNamespace
import os, sys
sys.path[:0]=[str(ROOT/'tests'),str(ROOT/'scripts')]
from scripts.contact_r52 import audit
import test_boris_nsp_runtime as nsp
import test_boris_dsp_runtime as dsp
import test_boris_weapon_visuals_runtime as visuals
from test_boris_nsp_runtime import GOBJ,PLAYER,MODEL,HAND
from test_boris_weapon_visuals_runtime import LEFT_HAND,NATIVE_DISPLAY,ACTION_SIZES
from scripts.boris.melee import load_melee,FEET,HANDS


def interpreter(pkg,c):
    import test_boris_melee_runtime as melee
    melee.PACKAGE=pkg
    melee.CONFIG=SimpleNamespace(rom=c/'ssb64asm_extra.z64',symbols=c/'symbols.log',
                                 native_rom=ROOT/'smashremix/roms/original.z64')
    melee.CompiledMeleeTests.setUpClass()
    f=melee.CompiledMeleeTests()
    f.moves['SLAP']=f.config['slap']
    f.test_every_melee_record_uses_exact_exported_asset_and_own_script()
    f.test_native_scheduler_handles_repeated_and_skipped_frames_without_stale_hitboxes()
    f.test_jab_continuation_and_rapid_release_use_actual_boris_dispatch()
    f.test_native_jab_and_rapid_entries_resolve_boris_action_tables()
    f.test_native_aerial_landing_selector_preserves_specific_generic_and_autocancel_routes()
    ticks=0
    for name,m in f.moves.items():
        cpu=f.fixture()
        for joint in (9,15,26,28):
            cpu.write(PLAYER+0x8e8+4*joint,GOBJ+0x7000+joint*16)
        f.init_script(cpu,name)
        timing=f.schedule(name)
        for t in range(m['duration']*(3 if m['loop'] else 1)):
            frame=t%m['duration']
            f.tick(cpu,frame)
            boxes=[]
            for hit in m['hits']:
                if timing[hit['on']]<=frame<timing[hit['off']]:
                    bone=FEET[hit['foot']] if 'foot' in hit else HANDS[hit['hand']][1]
                    boxes.append([bone,*hit['offset'],hit['radius']])
                    if 'inside' in hit:boxes.append(hit['inside'])
                    damage=hit['damage']
            for i in range(4):
                base=melee.HIT+0xc4*i
                assert bool(cpu.read(base))==(i<len(boxes)),(name,t,i)
                if i>=len(boxes):continue
                bone,x,y,z,r=boxes[i]
                assert cpu.read(base+8)==bone and cpu.read(base+12)==damage
                assert cpu.read(base+0x14)==cpu.read(PLAYER+0x8e8+4*bone)
                assert [cpu.float_at(base+0x18+4*j) for j in range(4)]==[x,y,z,r]
            ticks+=1
    return dict(slots=len(f.moves),ticks=ticks,rapid_cycles=3,landing_routes=True)


def selection(pkg,c):
    config=SimpleNamespace(rom=c/'ssb64asm_extra.z64',symbols=c/'symbols.log',
                           native_rom=ROOT/'smashremix/roms/original.z64')
    dsp.PACKAGE=nsp.PACKAGE=pkg
    dsp.CONFIG=visuals.CONFIG=config
    class Fixture(visuals.CompiledWeaponVisualTests):
        switch_fixture=dsp.CompiledDSPTests.switch_fixture
        update=dsp.CompiledDSPTests.update
        test_wrap=dsp.CompiledDSPTests.test_switch_once_at_threshold_repeated_skipped_frames_and_wrap_both_kinetics
        test_interrupt=dsp.CompiledDSPTests.test_interruption_before_and_after_commit_restores_every_hand_form_and_lod
        dsp=dsp.CompiledDSPTests.dsp
    Fixture.setUpClass()
    f=Fixture()
    rec=f.labels['BorisWeaponsData.slap_record']
    assert rec==f.labels['BorisWeaponsData.weapons']+10*80
    palm=f.melee_data['RIGHT_2X_DISPLAY']
    assert f.rom.word(rec)==palm==f.rom.word(rec+4)
    assert f.rom.block(rec+8,64)==bytes(64)
    assert f.rom.word(rec+72)==0xec00ed and not f.rom.word(rec+76)
    f.weapon_records.append(dict(name='slap',gun=palm,flash=palm,actions=(0xec,0xed)))
    f.test_wrap()
    f.test_interrupt()
    count=0
    for detail in (1,2):
        cpu=f.fixture(form=2,detail=detail)
        cpu.write(GOBJ+0x2c,NATIVE_DISPLAY)
        f.install(cpu)
        changes=f.status_boundaries(cpu)
        for k,weapon in enumerate(f.weapon_records):
            cpu.write(PLAYER+0xadc,k)
            for air in (0,1):
                cpu.write(PLAYER+0x14c,air)
                cpu.run(f.label('initial_air_' if air else 'initial_ground_'),a0=GOBJ)
                status=weapon['actions'][air]
                assert changes[-1][0]==status
                if k==10:
                    for t in (1,11,16,38,0):
                        cpu.float_at(GOBJ+0x78,t)
                        cpu.run(f.labels['BorisSlap.main_'],a0=GOBJ)
                        assert cpu.read(PLAYER+0x24)==(status if t else 14 if air else 10)
            for a in [10,*ACTION_SIZES,*weapon['actions'],0xeb,0xee,0xa6,0x10004,10]:
                cpu.write(PLAYER+0x24,a)
                prev=(cpu.read(LEFT_HAND+0x50),cpu.read(HAND+0x50))
                if a in ACTION_SIZES or a in (0xa6,0x10004):
                    expected=tuple(MODEL+f.taunt_data[x+'_HAND_DISPLAY'] for x in ('LEFT','RIGHT'))
                else:
                    expected=(prev[0],MODEL+(f.usp_data['KEYBOARD_DISPLAY'] if a in (0xeb,0xee) else weapon['gun']))
                seen=[]
                cpu.traps[NATIVE_DISPLAY]=lambda x:seen.append((x.read(LEFT_HAND+0x50),x.read(HAND+0x50)))
                cpu.run(f.display,a0=GOBJ)
                assert seen==[expected] and cpu.read(PLAYER+0xadc)==k,(a,k,seen,expected)
                assert (cpu.read(LEFT_HAND+0x50),cpu.read(HAND+0x50))==prev
                count+=1
        f.install(cpu)
        assert not cpu.read(PLAYER+0xadc)
    return dict(display_checks=count,selections=len(f.weapon_records),entry_cases=44,wrap=True,interruption=True)


def inspect(pkg,c):
    info=read(c/'build.json')
    audit.D=pkg.parent
    scan=audit.Scan.__new__(audit.Scan)
    scan.rom=audit.CssRom(c/'ssb64asm_extra.z64')
    scan.labels=audit.symbols(c/'symbols.log')
    scan.table=audit.compiled_file_table(scan.rom)
    scan.ids={'BORIS':int(info['fighter_id'],16)}
    # Same fighter dimensions as R53. The standing opponents are the saved
    # target samples, independent of the much smaller scoped roster.
    scan.roster=read(BASE/'Dragonite/roster.json')
    scan.roster['BORIS']['id']=scan.ids['BORIS']
    scan.start('BORIS')
    data=load_melee(pkg/'melee.json')
    results={}
    misses=[]
    for m in [*data['moves'],data['slap']]:
        s=m['slot']
        for a in m['actions']:
            fid,cmd,flags=scan.route(a)
            assert scan.data(fid)==(pkg/'animations'/(s+'.bin')).read_bytes(),(s,a,fid)
            assert cmd==scan.labels['BorisMeleeData.'+s+'_moveset'],(s,a,hex(cmd))
            if not m['hits']:continue
            events=scan.commands(cmd)
            ticks=[t for t,_ in events]
            windows=m['markers']
            assert ticks==[t for hit in m['hits'] for t in range(windows[hit['on']],windows[hit['off']])],s
            for t,hits in events:
                part=next(x for x in m['hits'] if windows[x['on']]<=t<windows[x['off']])
                assert hits[0][0]+4==(28 if 'foot' in part else 16 if part['hand']=='right' else 10)
                assert len(hits)==1+int('inside' in part)
            volumes=scan.sample(fid,flags,events)
            out=results[s+hex(a)]={'ticks':ticks}
            if s.startswith(('GETUP','LEDGE')):continue
            for side in ([1,-1] if s=='DSMASH' else [-1] if s=='BAIR' else [1]):
                v=volumes
                if s=='DSMASH':v=v[v[:,0]<(15)] if side==1 else v[v[:,0]>15]
                distances={}
                for target in ('MARIO','KIRBY','PUFF','DONKEY'):
                    gap=scan.gaps(v,target,side).min()
                    if s.endswith('AIR'):
                        gap=scan.aerial(v,{'BAIR':'ba','DAIR':'da','UAIR':'ua'}.get(s,'fa'),target)
                    distances[target]=round(float(gap),2)
                    if gap>=0:misses.append([s,side,target,float(gap)])
                out[str(side)]=distances
                print(s,side,distances,flush=True)
    return dict(moves=results,misses=misses)


if __name__=='__main__':
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    folder=D/sys.argv[1]
    c=folder/'candidate'
    pkg=folder/'Boris'
    info=read(c/'build.json')
    assert sha(c/'ssb64asm_extra.z64')==info['rom_sha256'] and sha(c/'symbols.log')==info['symbols_sha256']
    for name,fn in [('contacts',inspect),('selector',selection),('interpreter',interpreter)]:
        if len(sys.argv)>2 and name not in sys.argv[2:]:continue
        result=fn(pkg,c)
        save(c/(name+'.json'),dict(rom=info['rom_sha256'],**result))
        print(name, result.get('misses',result.get('display_checks',result.get('ticks'))))
