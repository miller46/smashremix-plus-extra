"""Three shop-window actions driven by exactly the same clocks in the air and on the ground."""
from pathlib import Path
import wave
import numpy as np
from smashremix_extra.audio import vadpcm
from stage import HOME

def sound(pkg):
    path=pkg/'sounds'
    path.mkdir(exist_ok=True)
    if (path/'slam.aifc').exists():return
    raw=HOME/'music-1.5s-5c9a037d0628.wav'
    if not raw.exists():
        from stage import ROOT
        data=(ROOT/'extra_characters/_MisesSeminar/Mises/sounds/slam.aifc').read_bytes()
        (path/'slam.aifc').write_bytes(data)
        vadpcm.write_wav(pkg.parent/'book.wav',*vadpcm.decode_aifc(data))
        return
    with wave.open(str(raw)) as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(48000,2,2)
        x=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,6).mean(1)
    start=max(0,int(np.argmax(abs(x)))-953)
    x=x[start:start+7008].copy()
    x[:70]*=np.linspace(0,1,70);x[-570:]*=np.linspace(1,0,570)
    data=vadpcm.encode(np.rint(25200*x/max(abs(x))).astype(int).tolist(),16000)
    (path/'slam.aifc').write_bytes(data)
    y,sr=vadpcm.decode_aifc(data)
    vadpcm.write_wav(pkg.parent/'book.wav',y,sr)

def specials(source):
    text=source.replace('sltiu t2, t2, 2','sltiu t2, t2, 4').replace('1=Neutral','1=Neutral or Down')
    text=text.replace('    scope initial_usp_ground_',"""    scope initial_dsp_ground_: {
        j initial_
        lli a1, 0xE6
    }
    scope initial_dsp_air_: {
        j initial_
        lli a1, 0xE7
    }
    scope initial_usp_ground_""")
    text=text.replace('        lli t1, MisesMovesData.NSP_DURATION',"""        lw t1, 0x24(t0)
        sltiu t1, t1, 0xE6
        bnez t1, _ordinary
        lli t1, MisesMovesData.NSP_DURATION
        lli t1, MisesMovesData.DSP_DURATION
        _ordinary:""")
    text=text.replace('        li t9, 0x800D90E0',"""        // Market Correction. Hang for the windup and drive down once.
        lw t1, 0x24(t0)
        lli t2, 0xE7
        bne t1, t2, _gravity
        nop
        lw t1, EVENT_CURSOR(t0)
        bnez t1, _gravity
        nop
        lw t1, 0x18(sp)
        lwc1 f4, 0x78(t1)
        lui t2, 0x4140
        mtc1 t2, f6
        c.lt.s f4, f6
        nop
        bc1t _dispatch
        sw r0, VEL_Y(t0)
        lli t1, 1
        sw t1, EVENT_CURSOR(t0)
        lui t1, 0xC274 // -61
        sw t1, VEL_Y(t0)
        b _end
        nop
        _gravity:
        li t9, 0x800D90E0""").replace('        bc1t _dispatch\n        sw r0, VEL_Y(t0)','        bc1t _end\n        sw r0, VEL_Y(t0)')
    return text

BIND="""Character.edit_action_parameters(MISES,0xE6,File.MISES_ANIM_DSP_GROUND,MisesMovesData.dsp_ground,0x1)
Character.edit_action_parameters(MISES,0xE7,File.MISES_ANIM_DSP_AIR,MisesMovesData.dsp_air,0x1)
Character.edit_action(MISES,0xE6,0x12,MisesSpecial.nsp_main_,0,MisesSpecial.physics_,MisesSpecial.nsp_collision_)
Character.edit_action(MISES,0xE7,0x12,MisesSpecial.nsp_main_,0,MisesSpecial.physics_,MisesSpecial.nsp_collision_)
Character.table_patch_start(ground_dsp,Character.id.MISES,4)
dw MisesSpecial.initial_dsp_ground_
OS.patch_end()
Character.table_patch_start(air_dsp,Character.id.MISES,4)
dw MisesSpecial.initial_dsp_air_
OS.patch_end()"""

# Hit groups share a victim record within each strike.
def hit(j,i,point,r,dmg,angle,kb,growth,fixed=0,heavy=False):
    return 'HITBOX('+','.join(map(str,[j,i,0,*point,r,1,1,dmg,3 if heavy else 0,0,1,kb,fixed,growth,angle,0,2 if heavy else 1]))+')'

def script(label,events):
    lines=['    '+label+':','    Moveset.END_HITBOXES()']
    last=0
    for t,actions in sorted(events.items()):
        if t>last:lines.append(f'    Moveset.WAIT({t-last})')
        for e in actions:lines.append('    '+(e if e.startswith('dw ') else 'Moveset.'+e))
        last=t
    return '\n'.join(lines)+'\n    Moveset.END()\n'

SLAM='SFX(MisesSounds.FGM.SLAM)'
SPARK='CREATE_GFX(10,31,0,0,0,4,4,4)'
CLEAR=['END_HITBOXES()']
def data():
    m="""scope MisesMovesData {
    constant NSP_DURATION(46)
    constant DSP_DURATION(43)
    constant USP_DURATION(38)
    constant USP_LAUNCH(7)
    OS.align(4)
    launch_velocity:
    float32 14.0, 83.0
    fall_drift:
    float32 0.76
    landing_speed:
    float32 1.0
    empty_moveset:
    Moveset.END()
"""
    # First two impacts have fixed, shallow lift. Third spends the wind-up.
    def blow(j,amount,angle,kb,growth,fixed=0):
        return [hit(j,0,(-47,-12,10) if j==10 else (32,-5,0),139 if j==10 else 108,amount,angle,kb,growth,fixed,amount>8),
                hit(j-1,1,(38,0,0),113,amount,angle,kb,growth,fixed,amount>8)]
    m+=script('NSP_moveset',{5:['SFX(0x2B)'],6:blow(16,2,80,0,100,20),9:CLEAR,
        14:['SFX(0x43)',SPARK]+blow(10,4,84,0,100,24),18:CLEAR,
        25:[SLAM,'SCREEN_SHAKE(0)',SPARK]+blow(10,12,39,37,100),32:CLEAR})
    m+=script('USP_moveset',{5:['SFX(0x43)'],7:[SPARK,'CREATE_GFX(0,18,0,18,0,16,0,26)']+
              blow(10,10,81,35,94)+[hit(12,2,(0,0,0),118,10,81,35,94)],19:CLEAR})
    m+=script('dsp_ground',{6:[SPARK],15:[SLAM,'SCREEN_SHAKE(0)',
        'CREATE_GFX(0,18,0,18,240,16,0,26)','CREATE_GFX(0,18,0,18,-200,16,0,26)']+
        [hit(0,i,(0,65,z),137,16 if i==0 else 12,68,42,95,heavy=True) for i,z in enumerate([269,68,-126,-294])],22:CLEAR})
    m+=script('dsp_air',{6:[SPARK],12:['SFX(0x43)'],14:[SLAM,SPARK,
            hit(10,0,(-47,-12,10),139,15,270,30,91,heavy=True),
            hit(0,1,(0,52,119),149,15,270,30,91,heavy=True),
            hit(0,2,(0,54,-54),122,12,60,37,93)],29:CLEAR})
    return m+'}\n'
