scope MisesUniformData {
    constant ATTRIBUTES_DEPENDENCY(0x348)
    constant COSTUME_COUNT(4)
    constant JOINT_COUNT(6)
    constant COSTUME_SHIFT(5)
}
scope MisesUniforms {
    // a0 = fighter struct. Only volatile integer registers are touched.
    scope update_: {
        or      v0, r0, r0
        beqz    a0, _return
        nop
        lw      t0, 0x0008(a0)
        lli     at, Character.id.MISES
        bne     t0, at, _return
        nop
        lw      t0, 0x09C8(a0)
        beqz    t0, _return
        nop
        lw      t0, MisesUniformData.ATTRIBUTES_DEPENDENCY(t0)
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
        li      at, 0x4D495331
        bne     t1, at, _return
        nop
        lw      t1, 0x0008(t0)
        lli     at, 1
        bne     t1, at, _return
        nop
        lw      t1, 0x000C(t0)
        lli     at, MisesUniformData.COSTUME_COUNT
        bne     t1, at, _return
        nop
        lw      t1, 0x0010(t0)
        lli     at, MisesUniformData.JOINT_COUNT
        bne     t1, at, _return
        nop
        lw      t1, 0x0018(t0)
        lli     at, (1 << MisesUniformData.COSTUME_SHIFT)
        bne     t1, at, _return
        nop
        lw      t1, 0x0004(t0)
        addiu   at, t0, 0x0040
        bne     t1, at, _return
        nop
        lw      t1, 0x0014(t0)
        sltiu   at, t1, (0x40 + (MisesUniformData.COSTUME_COUNT << MisesUniformData.COSTUME_SHIFT))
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
        addiu   t4, t0, 0x0020              // actor DObj pointer offsets
        lw      t0, 0x0004(t0)              // selected immutable table
        lbu     t1, 0x0010(a0)
        sltiu   at, t1, MisesUniformData.COSTUME_COUNT
        bnez    at, _valid_costume
        nop
        or      t1, r0, r0                  // invalid native costume -> Vienna
        _valid_costume:
        sll     t1, t1, MisesUniformData.COSTUME_SHIFT
        addu    t0, t0, t1
        lli     t5, MisesUniformData.JOINT_COUNT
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
