// R46. Compute the largest contiguous, 8-byte aligned allocation.
// On entry t6 is the active upper bound and t7 its cursor. Return t8.
// No cursor is changed by a query. Only at, t6-t9 are scratch.
scope Stability {
    scope remaining_: {
        lui     t9, 0x8080
        addiu   t7, t7, 7
        addiu   at, r0, -8
        and     t7, t7, at
        sltu    at, t7, t6
        beqz    at, _second
        or      t8, r0, r0
        subu    t8, t6, t7
        _second:
        li      at, CharacterSelect.expansion_expansion_ram
        bne     t6, t9, _upper
        nop
        lw      t6, 4(at)
        b       _compare
        lw      t7, 0(at)
        _upper:
        or      t6, t9, r0
        lw      t7, 8(at)
        bnez    t7, _compare
        nop
        OS.read_word(custom_heap_address, t7)
        _compare:
        lui     at, 0x8000
        sltu    at, t7, at
        bnez    at, _done
        addiu   t7, t7, 7
        addiu   at, r0, -8
        and     t7, t7, at
        sltu    at, t7, t6
        beqz    at, _done
        subu    t9, t6, t7
        sltu    at, t8, t9
        bnezl   at, _done
        or      t8, t9, r0
        _done:
        jr      ra
        nop
    }

    // Only reached on an empty object free list. Native malloc switches
    // regions forever on exhaustion. Use the existing object-limit exit.
    OS.patch_start(0x8540, 0x80007940)
    jal     grow_object_
    OS.patch_end()

    scope grow_object_: {
        or      t5, ra, r0
        jal     fits_
        nop
        beqz    t8, _refuse
        or      ra, t5, r0
        j       0x80004980
        nop
        _refuse:
        j       0x80007960
        nop
    }

    // Check exactly where the native malloc hook will allocate. An active
    // alternate heap is bounded and cannot fall back to either main bank.
    scope fits_: {
        OS.read_word(CharacterSelect.dynamic_css.alt_heap_pointer, t9)
        bnez    t9, _local
        nop
        li      t9, 0x800465E8
        lw      t6, 8(t9)
        lw      t7, 12(t9)
        or      t4, ra, r0
        jal     remaining_
        nop
        or      ra, t4, r0
        b       _test
        nop
        _local:
        lw      t6, 8(t9)
        lw      t7, 12(t9)
        addiu   t7, t7, 7
        addiu   at, r0, -8
        and     t7, t7, at
        sltu    t8, t7, t6
        beqz    t8, _test
        nop
        subu    t8, t6, t7
        _test:
        sltu    t8, t8, a0
        jr      ra
        xori    t8, t8, 1
    }

    // Stopwatch's optional background uses a renderer requiring a valid
    // object. Check the signed limit, free list and size before drawing.
    scope can_draw_: {
        lui     t9, 0x8004
        lh      t7, 0x6A12(t9)
        addiu   at, r0, -1
        beq     t7, at, _free
        lw      t6, 0x6A0C(t9)
        slt     t8, t6, t7
        beqz    t8, _done
        nop
        _free:
        lw      t8, 0x67FC(t9)
        bnez    t8, _done
        nop
        j       fits_
        lhu     a0, 0x6A10(t9)
        _done:
        jr      ra
        nop
    }
}
