scope GyaradosSpecials {
    constant THROW_GROUND(0xE4)
    constant THROW_AIR(0xE5)
    constant BEAM_GROUND(0xE6)
    constant BEAM_AIR(0xE7)
    constant EVENT_COUNT(0x17C)
    constant STARTED(0x184)
    constant STATUS_CALLBACK(0xA0C)
    // Per-port owner survives aerial attacks, but is cleared on ground contact.
    OS.align(4)
    stalled:
    dw 0,0,0,0
    include "./fire_cells.asm"
    OS.align(4)
    fire_moveset:
    Moveset.END_HITBOXES()
    Moveset.WAIT(9)
    // Protect the gap to the muzzle, including when touching a short defender.
    Moveset.HITBOX(5,0,0,0,47,245,556,1,1,6,0,0,1,15,0,35,33,2,2)
    Moveset.HITBOX(10,1,0,0,0,0,512,1,1,6,0,0,1,15,0,35,33,2,2)
    Moveset.HITBOX(5,2,0,0,82,468,508,1,1,6,0,0,1,15,0,35,33,2,2)
    Moveset.WAIT(14)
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
        sw r0, 0x180(t0)
        sw r0, STARTED(t0)
        li t1, cleanup_
        sw t1, STATUS_CALLBACK(t0)
        lw t2,0x24(t0)
        lli t3,BEAM_AIR
        bne t2,t3,_ready
        nop
        lbu t2,0xD(t0)
        sltiu t3,t2,4
        beqz t3,_ready
        sll t2,t2,2
        li t3,stalled
        addu t2,t2,t3
        lw t3,0(t2)
        beq t3,t0,_ready
        nop
        sw t0,0(t2)
        sw r0,0x4C(t0)
        lbu t2,0x18D(t0)
        andi t2,t2,0x7F
        sb t2,0x18D(t0)
        _ready:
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
        sltiu t2,t1,3
        beqz t2,_duration
        sll t2,t1,1
        sll t3,t1,2
        addu t2,t2,t3
        addiu t1,t2,GyaradosMovesData.RELEASE_FRAME
        mtc1 t1, f6
        cvt.s.w f6, f6
        c.le.s f6, f4
        nop
        bc1f _duration
        nop
        lw t1,EVENT_COUNT(t0)
        addiu t1,t1,1
        sw t1, EVENT_COUNT(t0) // consume before allocation, including pool failure
        jal fire_
        nop
        _duration:
        lw a0, 0x18(sp)
        lli t1, GyaradosMovesData.THROW_DURATION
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
        lli t1, GyaradosMovesData.IGNITION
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
        lli t1, GyaradosMovesData.BEAM_DURATION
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
        sw r0, 0x180(t0)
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
        lbu t1,0xD(a0)
        sltiu t2,t1,4
        beqz t2,_end
        sll t1,t1,2
        li t2,stalled
        addu t2,t2,t1
        sw r0,0(t2)
        _end:
        j 0x800DEE98
        nop
    }

    OS.align(16)
    projectile:
    dw 0, 1, Character.GYARADOS_file_6_ptr, 0, 0x1C000000
    dw projectile_main_, 0x80167C04, remove_, remove_, remove_, remove_
    dw 0x80168A14, remove_, 0, 0, 0

    scope fire_: {
        addiu sp, sp, -0x40
        sw ra, 0x3C(sp)
        sw a0, 0x18(sp)
        sw s1, 0x30(sp)
        li t0, 0xbd333c9c
        sw t0, 0x20(sp)
        li t0, 0xc3554ef4
        sw t0, 0x24(sp)
        li t0, 0x438e8d52
        sw t0, 0x28(sp)
        lw t0, 0x84(a0)
        lw a0, GyaradosMovesData.MOUTH_JOINT(t0)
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
        lli t1, GyaradosMovesData.PROJECTILE_LIFETIME
        sw t1, 0x268(t0)
        lw t1, 0x18(t0)
        mtc1 t1, f4
        cvt.s.w f4, f4
        li t1, GyaradosMovesData.SPEED_BITS
        mtc1 t1, f6
        mul.s f4, f4, f6
        swc1 f4, 0x20(t0)
        // Sample the stick on the release tick, after the neutral input.
        lw t2,EVENT_COUNT(s1)
        lli t3,1
        bne t2,t3,_locked
        nop
        lb t2, 0x1C3(s1)
        sw t2,0x180(s1)
        _locked:
        lw t2,0x180(s1)
        addiu t3,t2,12
        sltiu t3,t3,25
        beqz t3,_bend
        nop
        or t2,r0,r0
        _bend:
        mtc1 t2,f8
        cvt.s.w f8,f8
        lui t2,0x3F40
        mtc1 t2,f10
        mul.s f8,f8,f10
        swc1 f8,0x24(t0)
        sw r0, 0x28(t0)
        sw v0, 0x2C(sp)
        jal draw_water_
        or a0,v0,r0
        lw t1,EVENT_COUNT(s1)
        lli t2,1
        bne t1,t2,_quiet
        nop
        jal FGM.play_
        lli a0, GyaradosSounds.FGM.RAGE
        _quiet:
        lw v0, 0x2C(sp)
        _end:
        lw s1, 0x30(sp)
        lw ra, 0x3C(sp)
        jr ra
        addiu sp, sp, 0x40
    }
    scope draw_water_: {
        // This projectile alone owns its display pointer. The relocated
        // file is shared, immutable and already loaded by the weapon.
        lw t1,0x74(a0)
        lw t0,0x84(a0)
        lw t2,0x268(t0)
        lli t3,GyaradosMovesData.PROJECTILE_LIFETIME
        subu t3,t3,t2
        // Twelve growing sections, then four cycling foam phases.
        sltiu t4,t3,12
        bnez t4,_cell
        nop
        andi t3,t3,3
        addiu t3,t3,12
        _cell:
        sll t3,t3,2
        li t4,fire_cells
        addu t3,t3,t4
        lw t3,0(t3)
        li t4,Character.GYARADOS_file_6_ptr
        lw t4,0(t4)
        beqz t4,_end
        nop
        addu t3,t3,t4
        sw t3,0x50(t1)
        // Point into the velocity, including when facing the opposite way.
        sw r0,0x30(t1)
        lw t2,0x20(t0)
        lwc1 f4,0x24(t0)
        // Approximate atan(vy/108) through full stick travel. Over a long
        // ribbon a linear pitch sends the leading foam off the shot axis.
        mul.s f8,f4,f4
        li t3,0x346A1362
        mtc1 t3,f6
        mul.s f8,f8,f6
        li t3,0x3C1741D1
        mtc1 t3,f6
        sub.s f6,f6,f8
        mul.s f4,f4,f6
        bgez t2,_pitch
        sw r0,0x34(t1)
        li t3,0x40490FDB
        // Keep the spray crest on the camera side of the blue outer layers.
        // Turn in the XY plane even when a reflector sends water back.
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
        jal draw_water_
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
