// One-shot clap and quake. Each actor owns its animation flags. Ground loss
// keeps the same action clock. A landing consumes the air attack once.
scope HulkSpecial {
    scope clap_ground_: {
        j begin_
        lli a1,0xE4
    }
    scope clap_air_: {
        j begin_
        lli a1,0xE5
    }
    scope smash_ground_: {
        j begin_
        lli a1,0xE6
    }
    scope smash_air_: {
        j begin_
        lli a1,0xE7
    }
    scope begin_: {
        addiu sp,sp,-0x28
        sw ra,0x20(sp)
        sw a0,0x24(sp)
        or a2,r0,r0
        lui a3,0x3F80
        jal 0x800E6F24
        sw r0,0x10(sp)
        lw a0,0x24(sp)
        lw t0,0x84(a0)
        sw r0,0x17C(t0)
        sw r0,0x180(t0)
        li t1,clear_
        sw t1,0xA0C(t0)
        lw ra,0x20(sp)
        jr ra
        addiu sp,sp,0x28
    }
    scope clear_: {
        lw t0,0x84(a0)
        sw r0,0x17C(t0)
        jr ra
        sw r0,0x180(t0)
    }
    scope main_: {
        lw t0,0x84(a0)
        lwc1 f4,0x78(a0)
        trunc.w.s f6,f4
        mfc1 t1,f6
        nop
        bnez t1,_advance
        lw t2,0x17C(t0)
        bnez t2,_exit
        nop
        jr ra
        nop
        _advance:
        lli t3,1
        sw t3,0x17C(t0)
        lw t2,0x24(t0)
        sltiu t3,t2,0xE6
        bnez t3,_clap
        nop
        sltiu t3,t1,HulkMovesData.SMASH_DURATION
        beqz t3,_exit
        lli t3,0xE7
        bne t2,t3,_return
        sltiu t3,t1,HulkMovesData.DIVE
        bnez t3,_return
        lw t3,0x180(t0)
        bnez t3,_return
        lw t3,0x14C(t0)
        beqz t3,_return
        lui t4,0xC2A0 // -80 Y on the first downswing only
        sw t4,0x4C(t0)
        lli t3,1
        jr ra
        sw t3,0x180(t0)
        _clap:
        sltiu t3,t1,HulkMovesData.CLAP_DURATION
        beqz t3,_exit
        nop
        _return:
        jr ra
        nop
        _exit:
        j 0x800DEE54
        nop
    }
    scope physics_: {
        lw t0,0x84(a0)
        lw t0,0x14C(t0)
        bnez t0,_air
        nop
        j 0x800D8BB4
        nop
        _air:
        j 0x800D90E0
        nop
    }
    scope collision_: {
        lw t0,0x84(a0)
        lw t0,0x14C(t0)
        bnez t0,_air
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
        addiu sp,sp,-0x28
        sw ra,0x20(sp)
        sw a0,0x24(sp)
        jal 0x800DEE98
        lw a0,0x84(a0)
        lw a0,0x24(sp)
        lli a1,0x3B
        or a2,r0,r0
        lui a3,0x3F80
        jal 0x800E6F24
        sw r0,0x10(sp)
        lw ra,0x20(sp)
        jr ra
        addiu sp,sp,0x28
    }
}
