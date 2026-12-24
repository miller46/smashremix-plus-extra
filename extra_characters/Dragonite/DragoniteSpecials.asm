scope DragoniteSpecials {
    constant THROW_GROUND(0xE4)
    constant THROW_AIR(0xE5)
    constant BEAM_GROUND(0xE6)
    constant BEAM_AIR(0xE7)
    constant EVENT_COUNT(0x17C)
    constant STARTED(0x184)
    constant STATUS_CALLBACK(0xA0C)
    include "./fire_cells.asm"
    OS.align(4)
    fire_moveset:
    Moveset.END_HITBOXES()
    Moveset.WAIT(13)
    // Protect the gap to the muzzle, including when touching a short defender.
    Moveset.HITBOX(5,0,0,0,-120,245,310,1,1,8,0,2,1,15,0,35,33,2,2)
    Moveset.HITBOX(12,1,0,0,0,0,275,1,1,8,0,2,1,15,0,35,33,2,2)
    Moveset.WAIT(7)
    Moveset.END_HITBOXES()
    Moveset.END()

    scope throw_ground_: {
        j initial_
        lli a1, THROW_GROUND
    }
    scope throw_air_: {
        j initial_
        lli a1, THROW_AIR
    }
    scope beam_ground_: {
        j initial_
        lli a1, BEAM_GROUND
    }
    scope beam_air_: {
        j initial_
        lli a1, BEAM_AIR
    }
    scope initial_: {
        addiu sp, sp, -0x28
        sw ra, 0x14(sp)
        sw a0, 0x18(sp)
        or a2, r0, r0
        lui a3, 0x3F80
        jal 0x800E6F24
        sw r0, 0x10(sp)
        lw a0, 0x18(sp)
        lw t0, 0x84(a0)
        sw r0, EVENT_COUNT(t0)
        sw r0, STARTED(t0)
        li t1, cleanup_
        sw t1, STATUS_CALLBACK(t0)
        lw ra, 0x14(sp)
        jr ra
        addiu sp, sp, 0x28
    }
    scope throw_main_: {
        addiu sp, sp, -0x28
        sw ra, 0x14(sp)
        sw a0, 0x18(sp)
        lw t0, 0x84(a0)
        lw t1, 0x24(t0)
        lli t2, THROW_GROUND
        beq t1, t2, _active
        lli t2, THROW_AIR
        bne t1, t2, _end // a saved old callback must not fire after interruption
        nop
        _active:
        lwc1 f4, 0x78(a0)
        mtc1 r0, f6
        c.le.s f4, f6
        nop
        bc1f _running
        nop
        lw t1, STARTED(t0)
        bnez t1, _complete // after positive playback, zero is the native End sentinel
        nop
        c.lt.s f4, f6
        nop
        bc1t _complete // negative EOF is valid even if no positive frame was seen
        nop
        b _end // the first frame zero is a valid initial pose
        nop
        _running:
        lli t1, 1
        sw t1, STARTED(t0)
        lw t1, EVENT_COUNT(t0)
        bnez t1, _duration
        nop
        lli t1, DragoniteMovesData.RELEASE_FRAME
        mtc1 t1, f6
        cvt.s.w f6, f6
        c.le.s f6, f4
        nop
        bc1f _duration
        nop
        lli t1, 1
        sw t1, EVENT_COUNT(t0) // consume before allocation, including pool failure
        jal fire_
        nop
        _duration:
        lw a0, 0x18(sp)
        lli t1, DragoniteMovesData.THROW_DURATION
        mtc1 t1, f6
        cvt.s.w f6, f6
        lwc1 f4, 0x78(a0)
        c.le.s f6, f4
        nop
        bc1f _end
        nop
        _complete:
        jal 0x800DEE54
        lw a0, 0x18(sp)
        _end:
        lw ra, 0x14(sp)
        jr ra
        addiu sp, sp, 0x28
    }
    scope beam_main_: {
        addiu sp, sp, -0x28
        sw ra, 0x14(sp)
        sw a0, 0x18(sp)
        lw t0, 0x84(a0)
        lw t1, 0x24(t0)
        lli t2, BEAM_GROUND
        beq t1, t2, _active
        lli t2, BEAM_AIR
        bne t1, t2, _end // stale callbacks cannot ignite a later status
        nop
        _active:
        lwc1 f4, 0x78(a0)
        mtc1 r0, f6
        c.le.s f4, f6
        nop
        bc1f _running
        nop
        lw t1, STARTED(t0)
        bnez t1, _complete
        nop
        c.lt.s f4, f6
        nop
        bc1t _complete
        nop
        b _end
        nop
        _running:
        lli t1, 1
        sw t1, STARTED(t0)
        lw t1, EVENT_COUNT(t0)
        bnez t1, _duration
        nop
        lli t1, DragoniteMovesData.IGNITION
        mtc1 t1, f6
        cvt.s.w f6, f6
        c.le.s f6, f4
        nop
        bc1f _duration
        nop
        lli t1, 1
        sw t1, EVENT_COUNT(t0)
        nop
        lw a0, 0x18(sp)
        _duration:
        lli t1, DragoniteMovesData.BEAM_DURATION
        mtc1 t1, f6
        cvt.s.w f6, f6
        lw a0, 0x18(sp)
        lwc1 f4, 0x78(a0)
        c.le.s f6, f4
        nop
        bc1f _end
        nop
        _complete:
        jal 0x800DEE54
        lw a0, 0x18(sp)
        _end:
        lw ra, 0x14(sp)
        jr ra
        addiu sp, sp, 0x28
    }
    scope cleanup_: {
        lw t0, 0x84(a0)
        sw r0, EVENT_COUNT(t0)
        sw r0, STARTED(t0)
        jr ra
        nop
    }
    scope physics_: {
        lw t0, 0x84(a0)
        lw t0, 0x14C(t0)
        bnez t0, _air
        nop
        j 0x800D8BB4
        nop
        _air:
        j 0x800D90E0 // normal gravity/drift, including airborne ignition
        nop
    }
    scope collision_: {
        lw t0, 0x84(a0)
        lw t0, 0x14C(t0)
        bnez t0, _air
        nop
        li a1, depart_
        j 0x800DDDDC
        nop
        _air:
        li a1, land_
        j 0x800DE6E4
        nop
    }
    scope depart_: {
        lw a0, 0x84(a0)
        j 0x800DEEC8
        nop
    }
    scope land_: {
        lw a0, 0x84(a0)
        j 0x800DEE98
        nop
    }

    OS.align(16)
    projectile:
    dw 0, 1, Character.DRAGONITE_file_6_ptr, 0, 0x1C000000
    dw projectile_main_, 0x80167C04, remove_, remove_, remove_, remove_
    dw 0x80168A14, remove_, 0, 0, 0

    scope fire_: {
        addiu sp, sp, -0x40
        sw ra, 0x3C(sp)
        sw a0, 0x18(sp)
        sw s1, 0x30(sp)
        li t0, 0x00000000
        sw t0, 0x20(sp)
        li t0, 0xc1700000
        sw t0, 0x24(sp)
        li t0, 0x43380000
        sw t0, 0x28(sp)
        lw t0, 0x84(a0)
        lw a0, DragoniteMovesData.MOUTH_JOINT(t0)
        jal 0x800EDF24
        addiu a1, sp, 0x20
        sw r0, 0x28(sp)
        lw a0, 0x18(sp)
        lw s1, 0x84(a0)
        li a1, projectile
        addiu a2, sp, 0x20
        jal 0x801655C8
        lui a3, 0x8000
        beqz v0, _end
        nop
        lw t0, 0x84(v0)
        lli t1, DragoniteMovesData.PROJECTILE_LIFETIME
        sw t1, 0x268(t0)
        lw t1, 0x18(t0)
        mtc1 t1, f4
        cvt.s.w f4, f4
        li t1, DragoniteMovesData.SPEED_BITS
        mtc1 t1, f6
        mul.s f4, f4, f6
        swc1 f4, 0x20(t0)
        // Sample the stick on the release tick, after the neutral input.
        lb t2, 0x1C3(s1)
        addiu t3,t2,12
        sltiu t3,t3,25
        beqz t3,_bend
        nop
        or t2,r0,r0
        _bend:
        mtc1 t2,f8
        cvt.s.w f8,f8
        lui t2,0x3EC0
        mtc1 t2,f10
        mul.s f8,f8,f10
        swc1 f8,0x24(t0)
        sw r0, 0x28(t0)
        sw v0, 0x2C(sp)
        jal draw_flame_
        or a0,v0,r0
        jal FGM.play_
        lli a0, DragoniteSounds.FGM.RAGE
        lw v0, 0x2C(sp)
        _end:
        lw s1, 0x30(sp)
        lw ra, 0x3C(sp)
        jr ra
        addiu sp, sp, 0x40
    }
    scope draw_flame_: {
        // This projectile alone owns its display pointer. The relocated
        // file is shared, immutable and already loaded by the weapon.
        lw t1,0x74(a0)
        lw t0,0x84(a0)
        lw t2,0x268(t0)
        lli t3,DragoniteMovesData.PROJECTILE_LIFETIME
        subu t3,t3,t2
        srl t3,t3,1
        sltiu t4,t3,4
        bnez t4,_cell
        andi t3,t3,3
        addiu t3,t3,4
        _cell:
        sll t3,t3,2
        li t4,fire_cells
        addu t3,t3,t4
        lw t3,0(t3)
        li t4,Character.DRAGONITE_file_6_ptr
        lw t4,0(t4)
        beqz t4,_end
        nop
        addu t3,t3,t4
        sw t3,0x50(t1)
        // Point into the velocity, including when facing the opposite way.
        sw r0,0x30(t1)
        lw t2,0x20(t0)
        lwc1 f4,0x24(t0)
        li t3,0x3C8B4396 // 0.017 radians per vertical speed unit
        mtc1 t3,f6
        mul.s f4,f4,f6
        bgez t2,_pitch
        sw r0,0x34(t1)
        li t3,0x40490FDB
        // Keep the hot center on the camera side of the blue outer layers.
        // Turn in the XY plane even when a reflector sends fire back.
        mtc1 t3,f6
        sub.s f4,f6,f4
        _pitch:
        swc1 f4,0x38(t1)
        _end:
        jr ra
        nop
    }
    scope projectile_main_: {
        addiu sp,sp,-0x18
        sw ra,0x14(sp)
        jal draw_flame_
        nop
        lw a0,0x84(a0)
        lw ra,0x14(sp)
        j 0x80167FE8
        addiu sp,sp,0x18
    }
    scope remove_: {
        jr ra
        lli v0, 1
    }
}
