"""Exercise the stock action parser, ground/air impulse, exit and ledge paths."""
from tests.test_drmundo_recovery_runtime import MundoRecoveryCompiledTests,O,FP,TOP,ATTR
from check_fire import constructor
from pathlib import Path
import math

def test_pulse(ctx):
    L=ctx['L']
    c=constructor(ctx,'MundoPulse','MundoPulseArt')
    assert not c.read(ctx['P']+0x104)
    f=MundoRecoveryCompiledTests()
    f.rom=ctx['rom'];f.labels=L;f.own_id=ctx['kind'];f.package=ctx['PKG']
    for airborne in (0,1):
        for stick,entry,act in [(60,0x80151160,0xEE if airborne else 0xEB),
                                (-60,0x801511E0,0xE7 if airborne else 0xE6),
                                (0,0x80151098,0xE5 if airborne else 0xE4)]:
            for tap in (0,0x4000):
                c=f.fixture()
                c.write(FP+0x14c,airborne)
                c.write(FP+0x1be,tap,2);c.write(FP+0x1b6,0x4000,2)
                c.write(FP+0x1c3,stick,1)
                c.map(L['VsStats.usp_tracker'],bytes(0x30))
                c.map(L['Toggles.entry_announcer_mode']+4,bytes([0,0,0,2]))
                c.map(L['SinglePlayerModes.singleplayer_mode_flag'],bytes(4))
                c.run(0x80150F08 if airborne else entry,a0=O)
                assert c.statuses==([act] if tap else []),(airborne,stick,tap,c.statuses)
    print('All six native stick + B selectors and six no-tap controls passed.')
    travel={}
    for stick in (-60,0,60):
        c=f.fixture()
        c.write(FP+0x14c,1);c.write(FP+0x1c2,stick,1)
        c.float_at(FP+0x4c,-100);c.write(FP+0x18d,128,1)
        c.traps[0x801655c8]=lambda cpu:cpu.r.__setitem__(2,0)
        c.traps[L['FGM.play_']]=lambda cpu:None
        c.run(f.label('air_'),a0=O)
        x=y=0
        travel[stick]=[[0,0]]
        for t in range(1,40):
            f.tick(c,t)
            c.run(f.label('physics_'),a0=O)
            x+=c.float_at(FP+0x48);y+=c.float_at(FP+0x4c)
            travel[stick].append([round(x,3),round(y,3)])
        assert max(q[1] for q in travel[stick])>800
    assert travel[-60][-1][0]<0==travel[0][-1][0]<travel[60][-1][0]
    folder=ctx['OUT']/ctx['sys'].argv[1]
    (folder/'travel.json').write_text(ctx['json'].dumps(travel))
    print('Integrated native air velocity',max(y for x,y in travel[0]),'peak, steering',travel[60][-1])
    f.test_actual_native_cliff_wrapper_selects_landing_or_ledge_without_ecb_edits()
    f.test_actual_helpless_and_landing_initializer_reset_real_jump_byte_and_interrupt()
    f.test_original_fp_ownership_survives_native_service_replacement_and_routes_are_exact()
    f.test_initial_zero_terminal_zero_negative_and_late_callback_are_finite()
    wp=O+0x5000;w=O+0x4000;d=O+0x7000
    trace=[]
    for airborne in (0,1):
        for facing in (-1,1):
            for stick in (-127,-60,0,60,127):
                c=f.fixture()
                c.write(FP+0x14c,airborne);c.write(FP+0x44,facing);c.write(FP+0x1c2,stick,1)
                c.write(FP+0x18d,0x82,1);c.float_at(FP+0x4c,-100)
                c.write(w+0x84,wp);c.write(w+0x74,d)
                events=[];sounds=[]
                def spawn(cpu):
                    assert cpu.r[4]==O and cpu.r[5]==L['MundoPulse.projectile'] and cpu.r[17]==FP
                    events.append(cpu.float_at(O+0x78))
                    cpu.r[2]=w if facing>0 else 0
                c.traps[0x801655c8]=spawn
                c.traps[L['FGM.play_']]=lambda cpu:sounds.append(cpu.r[4])
                c.run(f.label('air_' if airborne else 'ground_'),a0=O)
                assert c.read(FP+0x18d,1)==2 and c.float_at(FP+0x4c)==0
                for t in range(1,19):
                    f.tick(c,t,parse=True)
                    if t==7:
                        assert not c.heals
                        assert c.float_at(FP+0x4c)==82
                        assert c.float_at(FP+0x48)==max(-80,min(stick,80))*.3125
                        assert c.read(FP+0x14c)==1 and c.read(FP+0x148,1)==c.read(ATTR+0x64)
                        f.tick(c,t)
                    for j,(bone,damage,size) in enumerate([(10,11,148),(8,9,176),(6,7,168)]):
                        h=FP+0x294+j*0xc4
                        assert bool(c.read(h))==(8<=t<=17),(j,t)
                        if 8<=t<=17:
                            assert tuple(c.read(h+4*k) for k in (1,2,3))==(0,bone,damage)
                            assert c.float_at(h+0x24)==size
                assert events==[7] and sounds==[23]
                if facing>0:
                    assert c.read(wp+0x100)==0 and c.float_at(wp+0x24)==36
                    for i in range(1,13):
                        c.run(L['MundoPulse.update_'],a0=w)
                        assert c.r[2]==int(i==12)
                        if i<12:assert c.read(d+0x50)==L['MundoPulseArt.frame'+str(i)]
                f.tick(c,40)
                assert c.read(FP+0x24)==0x3A
                trace.append(dict(airborne=airborne,stick=stick,facing=facing))
    print('Pulse constructor, non-damaging burst, all 20 launch cases, fast fall, parser, ledge, landing and helpless state passed.')
