// Hero Light. Display offsets in the resident spear bank, selected only during taunt.
scope CuRiastrad {
    OS.align(4)
    frames:
    dw CuRiastrad.phase_7, CuRiastrad.phase_7, CuRiastrad.phase_7, CuRiastrad.phase_7
    dw CuRiastrad.phase_11, CuRiastrad.phase_11, CuRiastrad.phase_13, CuRiastrad.phase_13
    dw CuRiastrad.phase_13, CuRiastrad.phase_13, CuRiastrad.phase_13, CuRiastrad.phase_18
    dw CuRiastrad.phase_18, CuRiastrad.phase_18, CuRiastrad.phase_18, CuRiastrad.phase_18
    dw CuRiastrad.phase_23, CuRiastrad.phase_23, CuRiastrad.phase_23, CuRiastrad.phase_23
    dw CuRiastrad.phase_27, CuRiastrad.phase_27, CuRiastrad.phase_27, CuRiastrad.phase_27
    dw CuRiastrad.phase_31, CuRiastrad.phase_32, CuRiastrad.phase_32, CuRiastrad.phase_34
    dw CuRiastrad.phase_35, CuRiastrad.phase_35, CuRiastrad.phase_35, CuRiastrad.phase_35
    dw CuRiastrad.phase_35, CuRiastrad.phase_40, CuRiastrad.phase_40, CuRiastrad.phase_23
    dw CuRiastrad.phase_23, CuRiastrad.phase_23, CuRiastrad.phase_13, CuRiastrad.phase_13
    dw CuRiastrad.phase_13, CuRiastrad.phase_13, CuRiastrad.phase_13, CuRiastrad.phase_13
    dw CuRiastrad.phase_11, CuRiastrad.phase_7, CuRiastrad.phase_7, CuRiastrad.phase_7
    // Chest, neck, spear shoulder, shield shoulder, shield, bracer, head.
    phase_7:
    dw 0, 0, 62904, 0, 0, 0, 0
    phase_11:
    dw 23984, 48568, 52696, 0, 0, 0, 0
    phase_13:
    dw 23984, 48568, 52696, 35024, 44072, 57560, 80848
    phase_18:
    dw 23984, 48568, 52696, 35024, 44072, 57560, 80888
    phase_23:
    dw 26896, 48568, 52696, 35024, 44072, 57560, 80888
    phase_27:
    dw 26896, 48568, 52696, 35024, 44072, 57560, 81656
    phase_31:
    dw 26896, 48568, 52696, 35024, 44072, 57560, 84040
    phase_32:
    dw 29808, 48568, 52696, 35024, 44072, 57560, 84040
    phase_34:
    dw 32720, 48568, 52696, 35024, 44072, 57560, 84040
    phase_35:
    dw 32720, 48568, 52696, 35024, 44072, 57560, 86424
    phase_40:
    dw 29808, 48568, 52696, 35024, 44072, 57560, 80888
    scope draw_: {
        lwc1 f4, 0x78(a0)
        trunc.w.s f4, f4
        mfc1 t6, f4
        nop
        addiu t6, t6, -7
        sltiu t7, t6, 48
        beqz t7, _native
        nop
        li t3, Character.CUCHULAINN_file_6_ptr
        lw t3, 0(t3)
        beqz t3, _native
        sll t6, t6, 2
        li t4, CuRiastrad.frames
        addu t4, t4, t6
        lw t4, 0(t4)
        _save:
        addiu sp, sp, -0x60
        sw ra, 0x58(sp)
        lw t1, 2304(t0)
        beqz t1, _missing
        nop
        lw t2, 0x50(t1)
        sw t1, 24(sp)
        sw t2, 28(sp)
        lw t1, 2324(t0)
        beqz t1, _missing
        nop
        lw t2, 0x50(t1)
        sw t1, 32(sp)
        sw t2, 36(sp)
        lw t1, 2336(t0)
        beqz t1, _missing
        nop
        lw t2, 0x50(t1)
        sw t1, 40(sp)
        sw t2, 44(sp)
        lw t1, 2312(t0)
        beqz t1, _missing
        nop
        lw t2, 0x50(t1)
        sw t1, 48(sp)
        sw t2, 52(sp)
        lw t1, 2316(t0)
        beqz t1, _missing
        nop
        lw t2, 0x50(t1)
        sw t1, 56(sp)
        sw t2, 60(sp)
        lw t1, 2340(t0)
        beqz t1, _missing
        nop
        lw t2, 0x50(t1)
        sw t1, 64(sp)
        sw t2, 68(sp)
        lw t1, 2328(t0)
        beqz t1, _missing
        nop
        lw t2, 0x50(t1)
        sw t1, 72(sp)
        sw t2, 76(sp)

        addiu t5, sp, 24
        addiu t6, sp, 80
        _apply:
        lw t1, 0(t5)
        lw t2, 0(t4)
        beqz t2, _next
        addu t2, t2, t3
        sw t2, 0x50(t1)
        _next:
        addiu t5, t5, 8
        bne t5, t6, _apply
        addiu t4, t4, 4

        jal 0x800F293C
        nop
        addiu t5, sp, 24
        addiu t6, sp, 80
        _restore:
        lw t1, 0(t5)
        lw t2, 4(t5)
        addiu t5, t5, 8
        bne t5, t6, _restore
        sw t2, 0x50(t1)
        lw ra, 0x58(sp)
        jr ra
        addiu sp, sp, 0x60
        _missing:
        addiu sp, sp, 0x60
        _native:
        j 0x800F293C
        nop
    }
}
