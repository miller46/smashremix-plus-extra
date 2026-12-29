        // Three rows of root and hand displays in this actor's model.
        or      t0, t9, r0
        beqz    t0, _return
        nop
        lw      t1, 0x0024(a0)
        addiu   t1, t1, -0xE4
        sltiu   t1, t1, 2
        beqz    t1, _closed
        lw      t2, 0x0180(a0)
        beqz    t2, _closed
        lw      t2, 0x0044(a0)
        addiu   t1, t0, 12
        bgez    t2, _apply
        nop
        addiu   t1, t1, 12
        b       _apply
        nop
        _closed:
        or      t1, t0, r0
        _apply:
        lli     t3, 0x08F8                 // root, left wrist, right wrist
        _part:
        addu    t4, a0, t3
        lw      t4, 0(t4)
        beqz    t4, _advance
        nop
        bne     t1, t0, _set
        lw      t5, 0x0050(t4)
        // Only undo our own overrides, including on interruption. Preserve
        // other hand displays when carrying items or posing in the menu.
        lw      t6, 12(t0)
        beq     t5, t6, _set
        lw      t6, 24(t0)
        bne     t5, t6, _advance
        nop
        _set:
        lw      t5, 0(t1)
        sw      t5, 0x0050(t4)
        _advance:
        addiu   t0, t0, 4
        addiu   t1, t1, 4
        addiu   t3, t3, 0x18
        sltiu   t4, t3, 0x0929
        bnez    t4, _part
        nop
