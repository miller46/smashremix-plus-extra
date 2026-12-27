// Each actor's FTAttributes holds its own resident table, even in a mirror match.
// Keep the CharEnvColor register contract from the Blitz render hook.
scope JimSuits {
    OS.align(4)
    include "./suit_parts.asm"
    scope update_: {
        lw t0,0x9C8(a0)
        beqz t0,_end
        nop
        lw t0,0x348(t0)
        andi t1,t0,3
        bnez t1,_end
        nop
        lui t1,0x8000
        sltu t2,t0,t1
        bnez t2,_end
        nop
        li t1,0x807FFEF0
        sltu t2,t1,t0
        bnez t2,_end
        nop
        lw t1,0(t0)
        li t2,0x4A494D34
        bne t1,t2,_end
        nop
        lbu t1,0x10(a0)
        andi t1,t1,3
        sll t1,t1,6
        addu t0,t0,t1
        addiu t0,t0,16
        li t1,part_offsets
        lli t2,14
        _loop:
        lhu t3,0(t1)
        addu t3,t3,a0
        lw t3,0(t3)
        beqz t3,_next
        nop
        lw t4,0(t0)
        sw t4,0x50(t3)
        _next:
        addiu t2,t2,-1
        addiu t1,t1,2
        bnez t2,_loop
        addiu t0,t0,4
        _end:
        jr ra
        nop
    }
    scope render_update_: {
        addiu   sp, sp, -0x0050
        sw      ra, 0x0000(sp)
        sw      at, 0x0004(sp)
        sw      v0, 0x0008(sp)
        sw      v1, 0x000C(sp)
        sw      a0, 0x0010(sp)
        sw      a1, 0x0014(sp)
        sw      a2, 0x0018(sp)
        sw      a3, 0x001C(sp)
        sw      t0, 0x0020(sp)
        sw      t1, 0x0024(sp)
        sw      t2, 0x0028(sp)
        sw      t3, 0x002C(sp)
        sw      t4, 0x0030(sp)
        sw      t5, 0x0034(sp)
        sw      t6, 0x0038(sp)
        sw      t7, 0x003C(sp)
        sw      t8, 0x0040(sp)
        sw      t9, 0x0044(sp)
        jal     update_
        or      a0, s8, r0
        lw      ra, 0x0000(sp)
        lw      at, 0x0004(sp)
        lw      v0, 0x0008(sp)
        lw      v1, 0x000C(sp)
        lw      a0, 0x0010(sp)
        lw      a1, 0x0014(sp)
        lw      a2, 0x0018(sp)
        lw      a3, 0x001C(sp)
        lw      t0, 0x0020(sp)
        lw      t1, 0x0024(sp)
        lw      t2, 0x0028(sp)
        lw      t3, 0x002C(sp)
        lw      t4, 0x0030(sp)
        lw      t5, 0x0034(sp)
        lw      t6, 0x0038(sp)
        lw      t7, 0x003C(sp)
        lw      t8, 0x0040(sp)
        lw      t9, 0x0044(sp)
        addiu   sp, sp, 0x0050
        j       CharEnvColor.override_env_color_._return
        nop
    }
}
