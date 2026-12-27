// All state is the fighter's own action. A hit, catch, stock reset or
// change of screen drops both cab and attack without a shared mode flag.
scope Prime {
    constant BOOST_TIME(34)
    OS.align(4)
    durations:
    db 40,0,36,0,28,18,0,0
    constant AXE(0xE4)
    constant FOLD(0xE6)
    constant DRIVE(0xE7)
    constant RAM(0xE8)
    constant UNFOLD(0xE9)
    constant BOOST(0xEB)
    OS.align(4)
    speed:; float32 0.0,52.0,72.0,36.0
    launch:; float32 39.0,114.0,0.72,1.0

    scope down_: {
        j enter_
        lli a1, FOLD
    }
    scope neutral_: {
        j enter_
        lli a1, AXE
    }
    scope up_: {
        j enter_
        lli a1, BOOST
    }
    scope enter_: {
        addiu sp,sp,-0x28
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        sw a1,0x1C(sp)
        or a2,r0,r0
        lui a3,0x3F80
        jal 0x800E6F24
        sw r0,0x10(sp)
        lw a0,0x18(sp)
        lw t0,0x84(a0)
        sw r0,0x17C(t0)
        lw t1,0x1C(sp)
        lli t2,BOOST
        bne t1,t2,_done
        sw r0,0x180(t0)
        jal spent_
        nop
        _done:
        lw ra,0x14(sp)
        jr ra
        addiu sp,sp,0x28
    }
    scope spent_: {
        lw t1,0x9C8(t0)
        lw t1,0x64(t1)
        jr ra
        sb t1,0x148(t0)
    }
    // Native action clock, including a terminal zero and a skipped last tick.
    scope main_: {
        lw t0,0x84(a0)
        lw t1,0x24(t0)
        lli t2,DRIVE
        beq t1,t2,drive_
        nop
        lwc1 f4,0x78(a0)
        mtc1 r0,f6
        c.lt.s f4,f6
        nop
        bc1t _ended
        nop
        c.eq.s f4,f6
        nop
        bc1f _active
        nop
        lw t3,0x17C(t0)
        bnez t3,_ended
        nop
        jr ra
        nop
        _active:
        trunc.w.s f6,f4
        mfc1 t3,f6
        sw t3,0x17C(t0)
        lli t2,BOOST
        bne t1,t2,_ordinary
        nop
        sltiu t2,t3,BOOST_TIME
        beqz t2,_ended
        nop
        sltiu t2,t3,7
        bnez t2,_wait
        nop
        lw t2,0x180(t0)
        beqz t2,launch_
        nop
        _wait:
        jr ra
        nop
        _ordinary:
        addiu t2,t1,-AXE
        li t4,durations
        addu t4,t4,t2
        lbu t4,0(t4)
        sltu t2,t3,t4
        bnez t2,_wait
        nop
        _ended:
        lli t2,FOLD
        beq t1,t2,enter_
        lli a1,DRIVE
        lli t2,RAM
        beq t1,t2,enter_
        lli a1,DRIVE
        lli t2,BOOST
        beq t1,t2,helpless_
        nop
        j 0x800DEE54
        nop
    }
    scope drive_: {
        // Use the player's mapped taps, never a held B or another port.
        lhu t2,0x1BE(t0)
        lhu t3,0x1B6(t0)
        and t3,t2,t3
        beqz t3,_attack
        nop
        lb t4,0x1C3(t0)
        slti t4,t4,40
        beqz t4,up_
        nop
        j enter_
        lli a1,UNFOLD
        _attack:
        lhu t3,0x1B4(t0)
        and t3,t2,t3
        bnez t3,enter_
        lli a1,RAM
        lhu t3,0x1B8(t0)
        and t3,t2,t3
        bnez t3,enter_
        lli a1,UNFOLD
        jr ra
        nop
    }
    scope physics_: {
        lw t0,0x84(a0)
        lw t1,0x24(t0)
        addiu t2,t1,-FOLD
        sltiu t2,t2,4
        beqz t2,_normal
        nop
        lli t2,DRIVE
        beq t1,t2,_steer
        nop
        lw t3,0x17C(t0)
        lli t2,RAM
        beq t1,t2,_ram
        nop
        lli t2,FOLD
        bne t1,t2,_park
        nop
        addiu t3,t3,-8
        _ram:
        slti t2,t3,4
        bnez t2,_park
        nop
        slti t2,t3,15
        bnez t2,_velocity
        lli t4,8
        slti t2,t3,19
        bnez t2,_velocity
        lli t4,12
        b _park
        nop
        _steer:
        lb t2,0x1C2(t0)
        slti t3,t2,-23
        bnez t3,_face
        addiu t5,r0,-1
        slti t3,t2,24
        bnez t3,_park
        lli t5,1
        _face:
        sw t5,0x44(t0)
        b _velocity
        lli t4,4
        _park:
        or t4,r0,r0
        _velocity:
        li t2,speed
        addu t2,t2,t4
        lwc1 f4,0(t2)
        swc1 f4,0x60(t0)
        lw t3,0x44(t0)
        mtc1 t3,f6
        cvt.s.w f6,f6
        mul.s f4,f4,f6
        swc1 f4,0x48(t0)
        lw t3,0x14C(t0)
        bnez t3,_gravity
        nop
        j 0x800D87D0
        nop
        _gravity:
        lw t1,0x9C8(t0)
        or a0,t0,r0
        lw a1,0x58(t1)
        j 0x800D8D68
        lw a2,0x5C(t1)
        _normal:
        lw t2,0x14C(t0)
        bnez t2,_air
        nop
        j 0x800D8BB4
        nop
        _air:
        j 0x800D90E0
        nop
    }
    scope launch_: {
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        lw t1,0x14C(t0)
        bnez t1,_lift
        nop
        jal 0x800DEEC8
        or a0,t0,r0
        _lift:
        lw a0,0x18(sp)
        lw t0,0x84(a0)
        jal spent_
        nop
        lli t1,1
        sw t1,0x180(t0)
        li t1,launch
        lwc1 f4,0(t1)
        lw t2,0x44(t0)
        mtc1 t2,f6
        cvt.s.w f6,f6
        mul.s f4,f4,f6
        swc1 f4,0x48(t0)
        lw t1,4(t1)
        sw t1,0x4C(t0)
        lw ra,0x14(sp)
        jr ra
        addiu sp,sp,0x20
    }
    scope helpless_: {
        addiu sp,sp,-0x28
        sw ra,0x20(sp)
        sw a0,0x24(sp)
        li t1,launch
        lw a1,8(t1)
        or a2,r0,r0
        lli a3,1
        sw a3,0x10(sp)
        lw t2,12(t1)
        sw t2,0x14(sp)
        jal 0x801438F0
        sw r0,0x18(sp)
        lw a0,0x24(sp)
        lw ra,0x20(sp)
        lw t0,0x84(a0)
        j spent_
        addiu sp,sp,0x28
    }
    scope map_: {
        lw t0,0x84(a0)
        lw t1,0x14C(t0)
        bnez t1,_air
        nop
        li a1,depart_
        j 0x800DDDDC
        nop
        _air:
        lw t1,0x24(t0)
        lli t2,BOOST
        beq t1,t2,_recover
        nop
        li a1,land_
        j 0x800DE6E4
        nop
        _recover:
        li a1,recover_
        j 0x800DE80C
        nop
    }
    scope land_: {
        j 0x800DEE98
        lw a0,0x84(a0)
    }
    scope depart_: {
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        jal 0x800DEEC8
        lw a0,0x84(a0)
        lw a0,0x18(sp)
        lw ra,0x14(sp)
        addiu sp,sp,0x20
        lw t0,0x84(a0)
        lw t1,0x24(t0)
        lli t2,BOOST
        beq t1,t2,spent_
        nop
        jr ra
        nop
    }
    scope recover_: {
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        jal land_
        nop
        lw a0,0x18(sp)
        lw ra,0x14(sp)
        addiu sp,sp,0x20
        j enter_
        lli a1,0x3B
    }
}

scope PrimeMoves {
    OS.align(4)
    quiet:
    Moveset.END_HITBOXES()
    Moveset.END()
    axe:
    Moveset.END_HITBOXES()
    Moveset.WAIT(7)
    Moveset.SFX(0x006A)
    Moveset.WAIT(6)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(16,0,0,142,0,0,110,1,1,17,3,1,1,32,0,92,42,2,2)
    Moveset.HITBOX(16,1,0,40,0,0,72,1,1,14,1,1,1,26,0,83,49,2,2)
    Moveset.WAIT(8)
    Moveset.END_HITBOXES()
    Moveset.END()
    boost:
    Moveset.END_HITBOXES()
    Moveset.WAIT(5)
    Moveset.SFX(Optimus.FGM.THRUST)
    Moveset.WAIT(2)
    Moveset.CREATE_GFX(0,13,0,0,0,0,0,0)
    Moveset.HITBOX(16,0,0,35,0,0,82,1,1,12,0,1,1,30,0,84,78,0,2)
    Moveset.HITBOX(6,1,0,0,50,70,112,1,1,9,0,1,1,30,0,73,76,0,2)
    Moveset.WAIT(13)
    Moveset.END_HITBOXES()
    Moveset.END()
    unfold:
    Moveset.END_HITBOXES()
    Moveset.SFX(Optimus.FGM.SHIFT)
    Moveset.END()
    fold:
    Moveset.END_HITBOXES()
    Moveset.SFX(Optimus.FGM.SHIFT)
    Moveset.WAIT(8)
    ram:
    Moveset.END_HITBOXES()
    Moveset.SFX(Optimus.FGM.DIESEL)
    Moveset.WAIT(4)
    Moveset.HITBOX(5,0,0,0,-86,286,114,1,1,19,4,0,1,38,0,90,33,1,2)
    Moveset.HITBOX(5,1,0,0,43,249,120,1,1,19,4,0,1,38,0,90,33,1,2)
    Moveset.HITBOX(5,2,0,0,-82,100,122,1,1,16,3,0,1,34,0,88,40,1,2)
    Moveset.WAIT(11)
    Moveset.END_HITBOXES()
    Moveset.END()
}
Character.edit_action_parameters(OPTIMUS,0xe4,File.OPTIMUS_ANIM_AXE,PrimeMoves.axe,0x1)
Character.edit_action(OPTIMUS,0xe4,0x12,Prime.main_,0,Prime.physics_,Prime.map_)
Character.edit_action_parameters(OPTIMUS,0xe6,File.OPTIMUS_ANIM_FOLD,PrimeMoves.fold,0x1)
Character.edit_action(OPTIMUS,0xe6,0x12,Prime.main_,0,Prime.physics_,Prime.map_)
Character.edit_action_parameters(OPTIMUS,0xe7,File.OPTIMUS_ANIM_DRIVE,PrimeMoves.quiet,0x1)
Character.edit_action(OPTIMUS,0xe7,0x12,Prime.main_,0,Prime.physics_,Prime.map_)
Character.edit_action_parameters(OPTIMUS,0xe8,File.OPTIMUS_ANIM_RAM,PrimeMoves.ram,0x1)
Character.edit_action(OPTIMUS,0xe8,0x12,Prime.main_,0,Prime.physics_,Prime.map_)
Character.edit_action_parameters(OPTIMUS,0xe9,File.OPTIMUS_ANIM_UNFOLD,PrimeMoves.unfold,0x1)
Character.edit_action(OPTIMUS,0xe9,0x12,Prime.main_,0,Prime.physics_,Prime.map_)
Character.edit_action_parameters(OPTIMUS,0xeb,File.OPTIMUS_ANIM_BOOST,PrimeMoves.boost,0x1)
Character.edit_action(OPTIMUS,0xeb,0x12,Prime.main_,0,Prime.physics_,Prime.map_)
Character.edit_action_parameters(OPTIMUS,0x3a,File.OPTIMUS_ANIM_FALL_SPECIAL,PrimeMoves.quiet,0x1)
Character.edit_action_parameters(OPTIMUS,0x3b,File.OPTIMUS_ANIM_LANDING_SPECIAL,PrimeMoves.quiet,0x1)
Character.table_patch_start(air_nsp, Character.id.OPTIMUS, 4)
dw Prime.neutral_
OS.patch_end()
Character.table_patch_start(air_dsp, Character.id.OPTIMUS, 4)
dw Prime.down_
OS.patch_end()
Character.table_patch_start(air_usp, Character.id.OPTIMUS, 4)
dw Prime.up_
OS.patch_end()
Character.table_patch_start(ground_nsp, Character.id.OPTIMUS, 4)
dw Prime.neutral_
OS.patch_end()
Character.table_patch_start(ground_dsp, Character.id.OPTIMUS, 4)
dw Prime.down_
OS.patch_end()
Character.table_patch_start(ground_usp, Character.id.OPTIMUS, 4)
dw Prime.up_
OS.patch_end()
