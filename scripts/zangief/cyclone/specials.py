"""Separate the recovery from the two-turn walkable Down B."""
from pathlib import Path
BASE=Path(__file__).resolve().parents[3]/'artifacts/zangief/cyclone/old'
def put(p,s):p.write_text(s,encoding='utf8',newline='\n')
def install(s,pkg):
    s=s.replace('ANIM_LARIAT','ANIM_SKY').replace('lariat_moveset','sky_moveset').replace('ZangiefLariat','ZangiefSky')
    up=(BASE/'ZangiefLariat.asm').read_text().split('scope ZangiefLariat')[1]
    put(pkg/'ZangiefSky.asm','// Rising headbutt into special fall.\nscope ZangiefSky'+up)
    # Reuse the audited, per-fighter initializer. Reset scratch state on entry/exit.
    spin='scope ZangiefSpin'+up.split('    scope main_')[0].replace('0xEB','0xE6').replace('0xEE','0xE7')
    spin+='    scope cleanup_'+up.split('    scope cleanup_')[1].split('    scope collision_')[0]+SPIN
    put(pkg/'ZangiefLariat.asm',spin)
    data=(BASE/'moves_data.asm').read_text().split('    lariat_moveset:')[0]
    data=data.replace('LARIAT_DURATION(44)','LARIAT_DURATION(43)')
    for name,on,off,keys,dmg,bkb,kbg,angle in [
        ('sky',6,18,[(12,145),(10,118),(16,118),(6,134)],13,66,82,78),
        ('spin',8,32,[(10,137),(16,137),(9,140),(15,140)],14,42,95,39),
        ('short',8,22,[(10,125),(16,125),(9,128),(15,128)],11,39,86,44)]:
        data+=f'    {name}_moveset:\n    Moveset.END_HITBOXES()\n    Moveset.WAIT({on})\n    Moveset.SFX(0x002B)\n'
        for i,(joint,r) in enumerate(keys):
            data+=f'    Moveset.HITBOX({joint},{i},0,0,0,0,{r},1,1,{dmg},0,0,0,{bkb},0,{kbg},{angle},0,2)\n'
        data+=f'    Moveset.WAIT({off-on})\n    Moveset.END_HITBOXES()\n    Moveset.END()\n'
    # Whiffs get a short effort call after the catch window. A connection
    # changes status before this cue, so only the existing heave plays.
    cue='    Moveset.VOICE(Zangief.FGM.EFFORT)\n    Moveset.END()\n'
    first,rest=data.split('    start_moveset:',1)
    attempt,rest=rest.split('    hold_moveset:',1)
    assert attempt.count('    Moveset.END()')==1
    attempt=attempt.replace('    Moveset.END()\n',cue)
    miss='    miss_moveset:\n    Moveset.WAIT(10)\n'+cue
    data=first+'    start_moveset:'+attempt+miss+'    hold_moveset:'+rest
    s=s.replace('ZANGIEF_ANIM_SPD_AIR_WHIFF, ZangiefMovesData.empty_moveset',
                'ZANGIEF_ANIM_SPD_AIR_WHIFF, ZangiefMovesData.miss_moveset')
    put(pkg/'moves_data.asm',data+'}\n')
    spd=(BASE/'ZangiefSPD.asm').read_text()
    put(pkg/'ZangiefSPD.asm',spd.replace('scope plain_land_: {','scope plain_land_: {\n'+TOUCH))
    return s+'\n'+BIND
BIND="""include "./ZangiefLariat.asm"
Character.edit_action_parameters(ZANGIEF,0xE6,File.ZANGIEF_ANIM_LARIAT_GROUND,ZangiefMovesData.spin_moveset,0x1)
Character.edit_action_parameters(ZANGIEF,0xE7,File.ZANGIEF_ANIM_LARIAT_AIR,ZangiefMovesData.short_moveset,0x1)
Character.edit_action(ZANGIEF,0xE6,0x14,ZangiefSpin.main_,0,ZangiefSpin.physics_,ZangiefSpin.collision_)
Character.edit_action(ZANGIEF,0xE7,0x14,ZangiefSpin.main_,0,ZangiefSpin.physics_,ZangiefSpin.collision_)
Character.table_patch_start(ground_dsp, Character.id.ZANGIEF, 4)
dw ZangiefSpin.ground_
OS.patch_end()
Character.table_patch_start(air_dsp, Character.id.ZANGIEF, 4)
dw ZangiefSpin.air_
OS.patch_end()
"""
TOUCH="""        lw t0,0x84(a0)
        lw t1,0x24(t0)
        lli t2,0xE5
        bne t1,t2,_normal
        nop
        lwc1 f4,0x78(a0)
        lui t2,0x40C0
        mtc1 t2,f6
        c.le.s f4,f6
        nop
        bc1f _normal
        nop
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        jal 0x800DEE98
        or a0,t0,r0
        lw a0,0x18(sp)
        lw ra,0x14(sp)
        j initial_ground_
        addiu sp,sp,0x20
        _normal:"""

SPIN="""    scope main_: {
        lw t0,0x84(a0)
        lw t1,0x24(t0)
        lli t2,AIR_ACTION
        xor t1,t1,t2
        sltu t1,r0,t1
        // Active [8,22) in the air or [8,32) grounded.
        sll t2,t1,3
        sll t3,t1,1
        addu t2,t2,t3
        addiu t2,t2,22
        lwc1 f4,0x78(a0)
        trunc.w.s f6,f4
        mfc1 t3,f6
        nop
        sltu t4,t3,t2
        sltiu t5,t3,8
        xor t4,t5,t4
        sw t4,LAUNCHED(t0)
        addiu t2,t2,12
        sltu t2,t3,t2
        beqz t2,_done
        nop
        bnez t3,_record
        nop
        lw t2,STARTED(t0)
        bnez t2,_done
        nop
        jr ra
        nop
        _record:
        lli t1,1
        jr ra
        sw t1,STARTED(t0)
        _done:
        j 0x800DEE54
        sw r0,LAUNCHED(t0)
    }
    scope physics_: {
        lw t0,0x84(a0)
        lw t1,0x14C(t0)
        bnez t1,_air
        nop
        lw t1,LAUNCHED(t0)
        beqz t1,_ground
        nop
        // Demand local ground velocity only during the grounded hit window.
        // Ignore a small off-axis stick while the player is still holding down.
        lb t1,0x1C2(t0)
        addiu t2,t1,11
        sltiu t2,t2,23
        bnez t2,_project
        sw r0,0x60(t0)
        slti t2,t1,81
        bnez t2,_left
        nop
        lli t1,80
        _left:
        slti t2,t1,-80
        beqz t2,_speed
        nop
        addiu t1,r0,-80
        _speed:
        lw t2,0x44(t0)
        mult t1,t2
        mflo t1
        mtc1 t1,f4
        lui t1,0x3E40 // 3/16 per axis unit, capped at 15 vs run speed 44
        mtc1 t1,f6
        cvt.s.w f4,f4
        mul.s f4,f4,f6
        swc1 f4,0x60(t0)
        _project:
        // Project onto the floor like walking. Applying traction here used
        // to eat the requested speed before world displacement was computed.
        j 0x800D87D0
        nop
        _ground:
        j 0x800D8BB4
        nop
        _air:
        j 0x800D90E0
        nop
    }
    scope collision_: {
        lw t0,0x84(a0)
        lw t1,0x14C(t0)
        bnez t1,_air
        nop
        li a1,depart_
        j 0x800DDDDC
        nop
        _air:
        li a1,land_
        j 0x800DE6E4
        nop
    }
    scope depart_: {
        lw a0,0x84(a0)
        j 0x800DEEC8
        nop
    }
    scope land_: {
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        jal 0x800DEE98
        lw a0,0x84(a0)
        lw a0,0x18(sp)
        lw ra,0x14(sp)
        j 0x800DEE54
        addiu sp,sp,0x20
    }
    // Chain Remix's existing weapon check. Never write persistent player
    // invulnerability, never touch items, hand attacks, reflects or grabs.
    scope weapon_filter_: {
        OS.patch_start(0x60CF4,0x800E54F4)
        j weapon_filter_
        nop
        OS.patch_end()
        lw t2,8(s7)
        lli at,Character.id.ZANGIEF
        bne t2,at,_original
        nop
        lw t2,0x24(s7)
        andi t2,t2,0xFFFE
        lli at,GROUND_ACTION
        bne t2,at,_original
        nop
        lw t2,LAUNCHED(s7)
        beqz t2,_original
        nop
        or t6,r0,r0
        _original:
        j Item.FranklinBadge.grant_projectile_immunity_
        nop
    }
}
"""
