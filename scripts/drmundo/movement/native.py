"""Exercise M05's native state transitions in the bounded project CPU.
Reuse the gameplay fixtures, populate them with the installed M05 bindings,
and compare against M05's decoded surfaces and unchanged movement commands.
"""
from core import *
import numpy as np,re,struct
from tests import test_drmundo_motions_runtime as ground, test_drmundo_air_runtime as air
from tests.blitz_mips import symbols,signed
from scripts.blitz_humanoid.profile import chain,target
from SSB import N64,SSBtbl

assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
dest=OUT/sys.argv[1]
receipt=read(dest/'build.json')
rom=dest/'ssb64asm_extra.z64'
assert digest(rom)==receipt['sha256'] and files(PKG)==receipt['inputs']
table=SSBtbl.fromROM(N64(rom.read_bytes()))
labels=symbols(dest/'symbols.log')
manifest=read(PKG/'source-manifest.json')
ids={k:int(h,16) for k,h in re.findall(r'constant DRMUNDO_ANIM_(\w+)\(0x([\da-fA-F]+)\)',(dest/'File.asm').read_text())}
result=dict(sha256=receipt['sha256'])
def context(case,image):
    case.rom=image;case.labels=labels;case.package=PKG;case.manifest=manifest
    case.profile=read(PKG/'profile.json')
    case.own_id=int(receipt['id'],16)
    case.struct=labels['Character.DRMUNDO_character_struct']
    case.attrs=image.word(case.struct+0x60)
    case.main=(PKG/'main.bin').read_bytes()
    case.model=(PKG/'character.bin').read_bytes()
    case.size=struct.unpack_from('>f',case.main,case.attrs)[0]
    start=case.profile['descriptor']['high_offset']
    case.descriptor=case.model[start:start+27*44]
    case.table=table;case.files=ids
    case.motion=bytes(table[image.word(case.struct+4)].extract('data'))
    case.clock_rows=[];case.phase_rows=[]
    return case

def check_ground():
    c=context(ground.MundoMotionsCompiledTests(),ground.StatusRom(rom))
    c.motion_author={'actions':manifest['animations']}
    c.tuning=manifest['motion_authoring']['motion_tuning']
    c.rows=[];c.turn_rows=[];c.transition_rows=[]
    c.test_02_all_seven_initial_poses_actual_native_reset_load_and25_node_play()
    c.test_03_actual_root_script_native_clocks_loops_and_finite_completion()
    c.test_04_actual_run_physics_size_and_actual_packed_boot_world_plants()
    c.test_05_actual_walk_phase_transfer_and_original_turn_event_once()
    c.test_06_real_dash_run_threshold_overwrites_aliased_and_poisoned_old_poses()
    slips=[v for row in c.rows if row['optional_size']==1 for v in row['actual_boot_cloud_world_slip'].values()]
    result.update(ground_clocks=len(c.clock_rows),run_ticks=len(c.rows),peak_normal_run_slip=max(slips),
                  walk_transfers=len(c.phase_rows),turn_ticks=len(c.turn_rows),dash_thresholds=len(c.transition_rows))
    print(result)
    save(dest/'native-ground.json',result)

def check_air():
    c=context(air.MundoAirCompiledTests(),air.FullAirRom(rom))
    ref=evidence(PKG)
    c.ref=ref['reference'];c.phase=ref['phase']
    c.root_oracle={(r['slot'],r['tick'],r['initial_facing']):r for r in c.phase['root_rows']}
    c.air=dict(motion_tuning=manifest['air_authoring']['motion_tuning'],actions=manifest['animations'])
    c.root_allocation_rows=[];c.load_rows=[];c.root_rows=[];c.material_rows=[]
    fields=set(chain(c.model,c.profile['donor']['character']['table_head']))
    start=c.profile['descriptor']['high_offset']
    c.selected_displays={i:air.PART_MODEL+target(c.model,start+i*44+4) if start+i*44+4 in fields else 0 for i in range(25)}
    vertices=np.array(read(dest/'actor.json')['v'])
    c.clouds={i:vertices[vertices[:,0]==i,1:] for i in range(25) if (vertices[:,0]==i).any()}
    c.test_02_all22_native_initial_loads_poison_reset_and_actual_hidden_topology()
    c.test_04_shared_squat_four_private_updates_full_new_launch_and_jump_byte()
    c.test_07_landing_setground_byte_heavy23_game_samples_and_real_idle_finish()
    print('Air initial loads, shared launch and both landing clocks passed')
    O,FP=air.O,air.FP
    seams=[]
    def compare(slot,before,after):
        gap=max(float(np.linalg.norm(before[i]-after[i],axis=1).max()) for i in before)
        print(slot,'actual exit vertex gap',gap)
        assert gap<1.5
        seams.append([slot,gap])
    for side in (1,-1):
        cpu=c.actor('RUN_TURN',side)
        cpu.run(0x8013F208,a0=O,limit=300000)
        for t in range(1,29):
            c.advance(cpu)
            if t==28:before=c.world(cpu)
            cpu.run(0x8013F170,a0=O,limit=300000)
            assert signed(cpu.read(FP+0x44))==(side if t<19 else -side)
        assert cpu.read(FP+0x24)==16 and cpu.read(FP+0x8ec)==0
        compare('RUN_TURN',before,c.world(cpu))
    for slot in ('JUMP_F','JUMP_B','AIR_JUMP_F','AIR_JUMP_B'):
        cpu=c.actor(slot)
        double=slot.startswith('AIR')
        cpu.write(FP+0x14c,int(double));cpu.write(FP+0x148,int(double),1)
        cpu.write(FP+0x1c2,40 if slot.endswith('_F') else -40,1)
        cpu.float_at(FP+0xb18,70.);cpu.write(FP+0xb20,1);cpu.write(FP+0xb24,0);cpu.r[5]=1
        cpu.run(0x8013FD74 if double else 0x8013F880,a0=O,limit=300000)
        act,n,_=SLOTS[slot]
        callback=c.ref['routes'][slot]['callbacks'][0]
        for t in range(1,n+1):
            c.advance(cpu)
            if t==n:before=c.world(cpu)
            cpu.run(callback,a0=O,limit=300000)
            assert cpu.read(FP+0x24)==(act if t<n else 27 if double else 26)
        assert cpu.read(FP+0x8f0)==0
        falling='FALL_AERIAL' if double else 'FALL'
        c.verify_pose(cpu,falling,0)
        compare(slot,before,c.world(cpu))
        for t in range(1,34):
            c.advance(cpu)
            c.verify_pose(cpu,falling,t%32)
    result.update(air_loads=len(c.load_rows),squat_landing_rows=len(c.phase_rows),air_checks=len(c.clock_rows),
                  transition_gaps=seams,service_boundaries='Native CPU fixture. Allocation, terrain and graphics services external.')
    save(dest/'native-air.json',result)
if len(sys.argv)<3 or sys.argv[2]=='ground':check_ground()
if len(sys.argv)<3 or sys.argv[2]=='air':check_air()
