// Motion-clock drive. Only the matching grounded release may spend its
    // stride. Losing the floor keeps the action clock and clears ground drive.
    scope physics_: {
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        jal active_
        nop
        beqz v0,_end
        nop
        lw a0,0x18(sp)
        lw t0,0x84(a0)
        lw t1,0x24(t0)
        lw t2,0x14C(t0)
        bnez t2,_air
        nop
        lli t3,Action.ACHILLES_SPEAR_LOW_GROUND
        beq t1,t3,_drive
        lui t4,0x41C0 // tap 24
        lli t3,Action.ACHILLES_SPEAR_MIDDLE_GROUND
        beq t1,t3,_drive
        lui t4,0x4260 // running thrust 56
        lli t3,Action.ACHILLES_SPEAR_FULL_GROUND
        beq t1,t3,_drive
        lui t4,0x42C0 // all in 96
        lli t3,Action.ACHILLES_SHIELD_REACT_GROUND
        beq t1,t3,_drive
        lui t4,0x4240 // return step 48
        jal 0x800D8BB4
        nop
        b _end
        nop
        _drive:
        lwc1 f4,0x78(a0)
        lui t1,0x3F80
        mtc1 t1,f6
        c.lt.s f4,f6
        nop
        bc1t _brake
        nop
        lui t1,0x4100
        mtc1 t1,f6
        c.lt.s f4,f6
        nop
        bc1f _brake
        nop
        lui t1,0x40C0
        mtc1 t1,f6
        c.lt.s f4,f6
        nop
        bc1t _apply
        nop
        lui t1,0x0080 // halve the positive normal speed for the last two ticks
        subu t4,t4,t1
        b _apply
        nop
        _brake:
        or t4,r0,r0
        _apply:
        sw t4,0x60(t0)
        jal 0x800D87D0 // native slope projection and facing, FP+60 is local
        nop
        b _end
        nop
        _air:
        // Approach with existing drift and gravity. Never stall or regain jumps.
        jal 0x800D90E0
        nop
        _end:
        lw ra,0x14(sp)
        jr ra
        addiu sp,sp,0x20
    }
