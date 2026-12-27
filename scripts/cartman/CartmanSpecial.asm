// Ground/air baton and Weight Gain 4000. Only completed gulps change size.
scope CartmanSpecial {
    scope baton_ground_: {
        j begin_
        lli a1,0xE4
    }
    scope baton_air_: {
        j begin_
        lli a1,0xE5
    }
    scope bulk_ground_: {
        j begin_
        lli a1,0xE6
    }
    scope bulk_air_: {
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
        bnez t3,_baton
        nop
        sltiu t3,t1,CartmanMovesData.BULK_DURATION
        beqz t3,_exit
        sltiu t3,t1,CartmanMovesData.GULP
        bnez t3,_return
        lw t3,0x180(t0)
        bnez t3,_return
        lli t3,1
        sw t3,0x180(t0)             // latch even on a held frame or at cap
        j grow_
        or a0,t0,r0
        _baton:
        sltiu t3,t1,CartmanMovesData.BATON_DURATION
        beqz t3,_exit
        nop
        _return:
        jr ra
        nop
        _exit:
        j 0x800DEE54
        nop
    }

    // Use only exact in-stock sizes. Preserve the menu, other ports and item sizes.
    scope grow_: {
        lw t0,8(a0)
        lli t1,Character.id.CARTMAN
        bne t0,t1,_done
        lbu t0,0xD(a0)
        sltiu t1,t0,4
        beqz t1,_done
        sll t0,t0,2
        li t1,Size.match_state_table
        addu t1,t1,t0
        lw t1,0(t1)
        bnez t1,_done
        nop
        li t1,Size.multiplier_table
        addu t1,t1,t0
        lw t0,0(t1)
        lui t2,0x3F80
        beq t0,t2,_write
        lui t2,0x3FA0               // 1.25
        beq t0,t2,_write
        lui t2,0x3FC0               // 1.50
        bne t0,t2,_done
        lui t2,0x3FF0               // 1.875
        _write:
        sw t2,0(t1)
        _done:
        jr ra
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
