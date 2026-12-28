scope CartmanUniformData {
    constant ATTRIBUTES_DEPENDENCY(0x348)
    constant COSTUME_COUNT(4)
    constant JOINT_COUNT(4)
    constant COSTUME_SHIFT(5)
}
scope CartmanUniforms {
    // a0 = fighter struct. Only volatile integer registers are touched.
    scope update_: {
        or      v0, r0, r0
        beqz    a0, _return
        nop
        lw      t0, 0x0008(a0)
        lli     at, Character.id.CARTMAN
        bne     t0, at, _return
        nop
        lw      t0, 0x09C8(a0)
        beqz    t0, _return
        nop
        lw      t0, CartmanUniformData.ATTRIBUTES_DEPENDENCY(t0)
        andi    at, t0, 3
        bnez    at, _return
        nop
        lui     at, 0x8000
        sltu    t1, t0, at
        bnez    t1, _return
        nop
        li      at, 0x807FFFE0
        sltu    t1, at, t0
        bnez    t1, _return
        nop
        lw      t1, 0x0000(t0)
        li      at, 0x43544D31
        bne     t1, at, _return
        nop
        lw      t1, 0x0008(t0)
        lli     at, 1
        bne     t1, at, _return
        nop
        lw      t1, 0x000C(t0)
        lli     at, CartmanUniformData.COSTUME_COUNT
        bne     t1, at, _return
        nop
        lw      t1, 0x0010(t0)
        lli     at, CartmanUniformData.JOINT_COUNT
        bne     t1, at, _return
        nop
        lw      t1, 0x0018(t0)
        lli     at, (1 << CartmanUniformData.COSTUME_SHIFT)
        bne     t1, at, _return
        nop
        lw      t1, 0x0004(t0)
        addiu   at, t0, 0x0040
        bne     t1, at, _return
        nop
        lw      t1, 0x0014(t0)
        sltiu   at, t1, (0xE8 + 0xD6 * 8)
        bnez    at, _return
        nop
        li      at, 0x0003FFFC
        sltu    at, t1, at
        beqz    at, _return
        nop
        addu    t2, t0, t1
        lui     at, 0x8080
        sltu    at, at, t2
        bnez    at, _return
        nop
        or      t9, t0, r0
        addiu   t4, t0, 0x0020              // actor DObj pointer offsets
        lw      t0, 0x0004(t0)              // selected immutable table
        lbu     t1, 0x0010(a0)
        sltiu   at, t1, CartmanUniformData.COSTUME_COUNT
        bnez    at, _valid_costume
        nop
        or      t1, r0, r0                  // invalid native costume -> Red
        _valid_costume:
        sll     t1, t1, CartmanUniformData.COSTUME_SHIFT
        addu    t0, t0, t1
        lli     t5, CartmanUniformData.JOINT_COUNT
        _loop:
        lhu     t6, 0x0000(t4)
        or      t8, t6, r0
        addu    t6, t6, a0
        lw      t6, 0x0000(t6)
        beqz    t6, _next
        nop
        lw      t7, 0x0000(t0)
        _install:
        sw      t7, 0x0050(t6)              // only this actor's DObj changes
        _next:
        addiu   t0, t0, 4
        addiu   t4, t4, 2
        addiu   t5, t5, -1
        bnez    t5, _loop
        nop
        // Independently restore all three accessory slots on any exit.
        lw      t1, 0x24(a0)
        lw      t2, 0xCC(t9)             // empty
        or      t3, t2, r0
        or      t4, t2, r0
        or      t5, r0, r0
        addiu   at, t1, -0xE4
        sltiu   at, at, 4
        bnez    at, _clock
        lli     at, 0xEB
        beq     t1, at, _clock
        lli     at, 0xEE
        beq     t1, at, _clock
        lli     at, 0xBD
        bne     t1, at, _expression
        nop
        b       _props
        lw      t5, 0xD0(t9)
        _expression:
        // The normal face was restored for this actor by the costume loop.
        sltiu   at, t1, 0xD6
        beqz    at, _props
        sll     t7, t1, 3
        addu    t7, t7, t9
        lhu     t8, 0xEC(t7)             // end (exclusive), zero for ordinary states
        beqz    t8, _props
        lw      t6, 4(a0)
        beqz    t6, _props
        nop
        lhu     t6, 0x78(t6)             // upper half of the float clock
        sltu    at, t6, t8
        beqz    at, _props
        lhu     t8, 0xE8(t7)
        sltu    at, t6, t8
        bnez    at, _props
        lhu     t8, 0xEA(t7)
        sltu    at, t6, t8
        subu    t7, t7, at
        lbu     t8, 0xEF(t7)             // 0xEE first expression, 0xEF second
        addu    t8, t8, t9
        b       _props
        lw      t5, 0(t8)
        _clock:
        lw      t6, 4(a0)
        beqz    t6, _props
        nop
        lw      t6, 0x78(t6)             // positive animation frame as IEEE bits
        sltiu   at, t1, 0xE6
        beqz    at, _drink
        lui     at, 0x41F0               // frame 30
        sltu    at, t6, at
        beqz    at, _props
        nop
        lw      t2, 0xC0(t9)             // baton
        b       _props
        lw      t5, 0xD0(t9)
        _drink:
        sltiu   at, t1, 0xE8
        beqz    at, _blast
        lui     at, 0x40C0               // frame 6
        sltu    at, t6, at
        bnez    at, _props
        lui     at, 0x41E8               // frame 29
        sltu    at, t6, at
        beqz    at, _flex
        nop
        lw      t3, 0xC4(t9)             // tin
        b       _props
        lw      t5, 0xD0(t9)
        _flex:
        lui     at, 0x4258               // frame 54
        sltu    at, t6, at
        beqz    at, _props
        nop
        b       _props
        lw      t5, 0xD4(t9)
        _blast:
        lui     at, 0x40A0               // frame 5
        sltu    at, t6, at
        bnez    at, _props
        lui     at, 0x41A0               // frame 20
        sltu    at, t6, at
        beqz    at, _props
        nop
        lw      t4, 0xC8(t9)             // plume
        lw      t5, 0xD0(t9)
        _props:
        lw      t6, 0x908(a0)            // engine joint 8
        beqz    t6, _tin
        nop
        sw      t2, 0x50(t6)
        _tin:
        lw      t6, 0x920(a0)            // engine joint 14
        beqz    t6, _gas
        nop
        sw      t3, 0x50(t6)
        _gas:
        lw      t6, 0x90C(a0)            // engine joint 9
        beqz    t6, _face
        nop
        sw      t4, 0x50(t6)
        _face:
        beqz    t5, _return
        lw      t6, 0x918(a0)            // engine joint 12
        beqz    t6, _return
        nop
        sw      t5, 0x50(t6)
        _return:
        jr      ra
        nop
    }

    // Same CharEnvColor battle/menu ABI as the existing Gengar-owned hook.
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
