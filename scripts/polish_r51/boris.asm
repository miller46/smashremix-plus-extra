
// The CSS normally advances the whole preview by two degrees on hover
// and by twenty on confirmation. Boris uses his own small, planted turn.
// All four callbacks saved ra before this point. a0 is the live fighter
// object, v0 the top DObj. t6 and t7 are dead before either continuation.
scope BorisPreview {
    hold_:
    lw      t6, 0x84(a0)
    lw      t6, 8(t6)
    lli     t7, Character.id.BORIS
    bne     t6, t7, _native
    nop
    sw      r0, 0x34(v0)
    jr      ra
    lw      v0, 0x74(a0)
    _native:
    swc1    f6, 0x34(v0)
    jr      ra
    lw      v0, 0x74(a0)

    confirm_:
    lw      t6, 0x84(a0)
    lw      t6, 8(t6)
    lli     t7, Character.id.BORIS
    bne     t6, t7, _read
    nop
    sw      r0, 0x34(v0)
    _read:
    jr      ra
    lwc1    f0, 0x34(v0)

    // VS, training, 1P, bonus. Replay each displaced constant load.
    OS.patch_start(0x132CD4, 0x80134A54)
    jal hold_
    nop
    OS.patch_end()
    OS.patch_start(0x132C1C, 0x8013499C)
    jal confirm_
    lui at, 0x8014
    OS.patch_end()
    OS.patch_start(0x142D64, 0x80133784)
    jal hold_
    nop
    OS.patch_end()
    OS.patch_start(0x142CAC, 0x801336CC)
    jal confirm_
    lui at, 0x8014
    OS.patch_end()
    OS.patch_start(0x13D228, 0x80135028)
    jal hold_
    nop
    OS.patch_end()
    OS.patch_start(0x13D170, 0x80134F70)
    jal confirm_
    lui at, 0x8014
    OS.patch_end()
    OS.patch_start(0x14A100, 0x801340D0)
    jal hold_
    nop
    OS.patch_end()
    OS.patch_start(0x14A048, 0x80134018)
    jal confirm_
    lui at, 0x8013
    OS.patch_end()
}
