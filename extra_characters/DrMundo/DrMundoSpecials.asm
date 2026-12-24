// Dr. Mundo's owned specials. Reversible Smash defaults, not League balance.
// No persistent owner pointers or immunity state survive either action.
scope DrMundoSpecials {
    constant THROW_GROUND(0xE4)
    constant THROW_AIR(0xE5)
    constant DOSAGE_GROUND(0xE6)
    constant DOSAGE_AIR(0xE7)
    constant EVENT_COUNT(0x17C)
    constant STARTED(0x184)
    constant STATUS_CALLBACK(0xA0C)
    OS.align(4)
    empty_moveset:; dw 0

    scope throw_ground_: {
        j initial_
        lli a1, THROW_GROUND
    }
    scope throw_air_: {
        j initial_
        lli a1, THROW_AIR
    }
    scope dosage_ground_: {
        j initial_
        lli a1, DOSAGE_GROUND
    }
    scope dosage_air_: {
        j initial_
        lli a1, DOSAGE_AIR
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
        lli t1, DrMundoMovesData.RELEASE_FRAME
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
        lli t1, DrMundoMovesData.THROW_DURATION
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
    scope dosage_main_: {
        addiu sp, sp, -0x28
        sw ra, 0x14(sp)
        sw a0, 0x18(sp)
        lw t0, 0x84(a0)
        lw t1, 0x24(t0)
        lli t2, DOSAGE_GROUND
        beq t1, t2, _active
        lli t2, DOSAGE_AIR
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
        lli t1, DrMundoMovesData.IGNITION
        mtc1 t1, f6
        cvt.s.w f6, f6
        c.le.s f6, f4
        nop
        bc1f _duration
        nop
        lli t1, 1
        sw t1, EVENT_COUNT(t0)
        jal MundoFire.toggle_
        lw a0, 0x18(sp)
        _duration:
        lli t1, DrMundoMovesData.DOSAGE_DURATION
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
    dw 0, 1, Character.DRMUNDO_file_6_ptr, 0, 0x1C000000
    dw projectile_main_, 0x80167C04, remove_, remove_, remove_, remove_
    dw 0x80168A14, remove_, 0, 0, 0

    scope fire_: {
        addiu sp, sp, -0x40
        sw ra, 0x14(sp)
        sw a0, 0x18(sp)
        sw s1, 0x30(sp)
        li t0, DrMundoCleaverVisual.LOCAL_X_BITS
        sw t0, 0x20(sp)
        li t0, DrMundoCleaverVisual.LOCAL_Y_BITS
        sw t0, 0x24(sp)
        li t0, DrMundoCleaverVisual.LOCAL_Z_BITS
        sw t0, 0x28(sp)
        lw t0, 0x84(a0)
        lw a0, DrMundoMovesData.HAND_STRUCT_OFFSET(t0)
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
        lli t1, DrMundoMovesData.PROJECTILE_LIFETIME
        sw t1, 0x268(t0)
        lw t1, 0x18(t0)
        mtc1 t1, f4
        cvt.s.w f4, f4
        li t1, DrMundoMovesData.SPEED_BITS
        mtc1 t1, f6
        mul.s f4, f4, f6
        swc1 f4, 0x20(t0)
        sw r0, 0x24(t0)
        sw r0, 0x28(t0)
        // TRS kind 28 reads Euler radians at +30/+34/+38. +3C belongs
        // to scale. Mirror the mesh in Y, then roll in the screen plane.
        // -3 degrees matches the fitted weapon at release on frame 14.
        lw t1, 0x74(v0)
        sw r0, 0x30(t1)
        lw t2, 0x18(t0)
        li t3, 0xBD567750
        bgez t2, _released
        sw r0, 0x34(t1)
        li t2, 0x40490FDB
        sw t2, 0x34(t1)
        li t3, 0x3D567750
        _released:
        sw t3, 0x38(t1)
        sw v0, 0x2C(sp)
        jal MundoHand.release_
        lw a0, 0x18(sp)
        jal FGM.play_
        lli a0, MundoSounds.FGM.CLEAVER
        lw v0, 0x2C(sp)
        _end:
        lw s1, 0x30(sp)
        lw ra, 0x14(sp)
        jr ra
        addiu sp, sp, 0x40
    }
    // Nine degrees of cross-axis tilt. A 16-tick cycle against an
    // 18-tick revolution makes successive passes show a different edge.
    tilt:
    dw 0x00000000, 0x3D7637C3, 0x3DE379C1, 0x3E149B09
    dw 0x3E20D97C, 0x3E149B09, 0x3DE379C1, 0x3D7637C3
    dw 0x00000000, 0xBD7637C3, 0xBDE379C1, 0xBE149B09
    dw 0xBE20D97C, 0xBE149B09, 0xBDE379C1, 0xBD7637C3
    scope projectile_main_: {
        lw t1, 0x74(a0)
        lw a0, 0x84(a0)
        lw t2, 0x268(a0)
        lli t3, DrMundoMovesData.PROJECTILE_LIFETIME + 1
        subu t2, t3, t2
        andi t2, t2, 15
        sll t2, t2, 2
        li t3, tilt
        addu t3, t3, t2
        lw t4, 0(t3)
        sw t4, 0x30(t1)
        lw t2, 0x18(a0)
        li t3, 0x3EB2B8C2
        bltz t2, _turn
        lui t4, 0x8000
        or t3, t3, t4
        _turn:
        mtc1 t3, f4
        lwc1 f6, 0x38(t1)
        add.s f6, f6, f4
        j 0x80167FE8
        swc1 f6, 0x38(t1)
    }
    scope remove_: {
        jr ra
        lli v0, 1
    }
}
