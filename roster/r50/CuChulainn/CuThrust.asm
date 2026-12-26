// Held-spear tap/hold melee Neutral B. No projectile allocation or shared edits.
scope CuThrust {
    constant WIND_GROUND(0xE4)
    constant WIND_AIR(0xE5)
    constant RELEASE_REQUESTED(0x17C)
    constant CHARGE(0x184)

    scope ground_: {
        j phase_
        lli a1, WIND_GROUND
    }
    scope air_: {
        j phase_
        lli a1, WIND_AIR
    }
    scope phase_: {
        j CuSpecials.initial_
        nop
    }
    scope active_: {
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.CUCHULAINN
        bne t1, t2, _not
        nop
        lw t1, 0x24(t0)
        lli t2, WIND_GROUND
        beq t1, t2, _yes
        lli t2, WIND_AIR
        beq t1, t2, _yes
        lli t2, Action.CUCHULAINN_THRUST_HOLD_GROUND
        beq t1, t2, _yes
        lli t2, Action.CUCHULAINN_THRUST_HOLD_AIR
        beq t1, t2, _yes
        lli t2, Action.CUCHULAINN_THRUST_TAP_GROUND
        beq t1, t2, _yes
        lli t2, Action.CUCHULAINN_THRUST_TAP_AIR
        beq t1, t2, _yes
        lli t2, Action.CUCHULAINN_THRUST_FULL_GROUND
        beq t1, t2, _yes
        lli t2, Action.CUCHULAINN_THRUST_FULL_AIR
        bne t1, t2, _not
        nop
        _yes:
        jr ra
        lli v0, 1
        _not:
        jr ra
        or v0, r0, r0
    }
    scope main_: {
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.CUCHULAINN
        bne t1, t2, _return
        nop
        lw t1, 0x24(t0)
        lli t2, WIND_GROUND
        beq t1, t2, _wind
        lli t2, WIND_AIR
        beq t1, t2, _wind
        lli t2, Action.CUCHULAINN_THRUST_HOLD_GROUND
        beq t1, t2, _hold
        lli t2, Action.CUCHULAINN_THRUST_HOLD_AIR
        bne t1, t2, _release
        nop
        _hold:
        j hold_main_
        nop
        _wind:
        j wind_main_
        nop
        _release:
        j release_main_
        nop
        _return:
        jr ra
        nop
    }
    scope wind_main_: {
        addiu sp, sp, -0x28
        sw ra, 0x20(sp)
        sw a0, 0x24(sp)
        lw t0, 0x84(a0)
        lhu t1, 0x1BC(t0)
        lhu t2, 0x1B6(t0)
        and t1, t1, t2
        bnez t1, _duration
        nop
        lli t1, 1
        sw t1, RELEASE_REQUESTED(t0)
        _duration:
        lw a0, 0x24(sp)
        jal CuSpecials.ended_
        lli a1, CuMovesData.THRUST_WIND_DURATION
        beqz v0, _end
        nop
        lw a0, 0x24(sp)
        lw t0, 0x84(a0)
        lw t1, RELEASE_REQUESTED(t0)
        bnez t1, _tap
        nop
        lw t1, 0x14C(t0)
        lli a1, Action.CUCHULAINN_THRUST_HOLD_GROUND
        beqz t1, _hold_phase
        nop
        lli a1, Action.CUCHULAINN_THRUST_HOLD_AIR
        _hold_phase:
        jal phase_
        nop
        b _end
        nop
        _tap:
        lw t1, 0x14C(t0)
        lli a1, Action.CUCHULAINN_THRUST_TAP_GROUND
        beqz t1, _tap_phase
        nop
        lli a1, Action.CUCHULAINN_THRUST_TAP_AIR
        _tap_phase:
        jal phase_
        nop
        _end:
        lw ra, 0x20(sp)
        jr ra
        addiu sp, sp, 0x28
    }
    scope hold_main_: {
        addiu sp, sp, -0x28
        sw ra, 0x20(sp)
        sw a0, 0x24(sp)
        lw t0, 0x84(a0)
        lwc1 f4, 0x78(a0)
        lli t1, CuMovesData.THRUST_MAX_CHARGE
        mtc1 t1, f6
        cvt.s.w f6, f6
        c.le.s f6, f4
        nop
        bc1f _buttons
        nop
        sw t1, CHARGE(t0)
        _buttons:
        lhu t1, 0x1BC(t0)
        lhu t2, 0x1B6(t0)
        and t1, t1, t2
        bnez t1, _end
        nop
        _release:
        lw t1, CHARGE(t0)
        sltiu t2, t1, CuMovesData.THRUST_MAX_CHARGE
        bnez t2, _tap
        nop
        lw t1, 0x14C(t0)
        lli a1, Action.CUCHULAINN_THRUST_FULL_GROUND
        beqz t1, _full_phase
        nop
        lli a1, Action.CUCHULAINN_THRUST_FULL_AIR
        _full_phase:
        lw a0, 0x24(sp)
        jal phase_
        nop
        b _end
        nop
        _tap:
        lw t1, 0x14C(t0)
        lli a1, Action.CUCHULAINN_THRUST_TAP_GROUND
        beqz t1, _tap_phase
        nop
        lli a1, Action.CUCHULAINN_THRUST_TAP_AIR
        _tap_phase:
        lw a0, 0x24(sp)
        jal phase_
        nop
        _end:
        lw ra, 0x20(sp)
        jr ra
        addiu sp, sp, 0x28
    }
    scope release_main_: {
        addiu sp, sp, -0x28
        sw ra, 0x20(sp)
        sw a0, 0x24(sp)
        jal active_
        nop
        beqz v0, _end
        nop
        lw a0, 0x24(sp)
        lw t0, 0x84(a0)
        lw t1, 0x24(t0)
        lli a1, CuMovesData.THRUST_FULL_DURATION
        lli t2, Action.CUCHULAINN_THRUST_FULL_GROUND
        beq t1, t2, _duration
        lli t2, Action.CUCHULAINN_THRUST_FULL_AIR
        beq t1, t2, _duration
        nop
        lli a1, CuMovesData.THRUST_TAP_DURATION
        _duration:
        jal CuSpecials.ended_
        nop
        beqz v0, _end
        nop
        jal 0x800DEE54
        lw a0, 0x24(sp)
        _end:
        lw ra, 0x20(sp)
        jr ra
        addiu sp, sp, 0x28
    }
    scope physics_: {
        addiu sp, sp, -0x20
        sw ra, 0x14(sp)
        sw a0, 0x18(sp)
        jal active_
        nop
        beqz v0, _end
        nop
        lw a0, 0x18(sp)
        lw t0, 0x84(a0)
        lw t0, 0x14C(t0)
        bnez t0, _air
        nop
        jal 0x800D8BB4
        nop
        b _end
        nop
        _air:
        jal 0x800D90E0
        nop
        _end:
        lw ra, 0x14(sp)
        jr ra
        addiu sp, sp, 0x20
    }
    scope collision_: {
        addiu sp, sp, -0x20
        sw ra, 0x14(sp)
        sw a0, 0x18(sp)
        jal active_
        nop
        beqz v0, _end
        nop
        lw a0, 0x18(sp)
        lw t0, 0x84(a0)
        lw t0, 0x14C(t0)
        // Tail calls: restore ra and pop this frame first. Jumping with ra still
        // pointing after `jal active_` re-entered this routine forever.
        lw ra, 0x14(sp)
        bnez t0, _air
        addiu sp, sp, 0x20
        li a1, CuSpecials.depart_
        j 0x800DDDDC
        nop
        _air:
        li a1, CuSpecials.land_
        j 0x800DE6E4
        nop
        _end:
        lw ra, 0x14(sp)
        jr ra
        addiu sp, sp, 0x20
    }
}
