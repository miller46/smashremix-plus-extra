// Follow the shield check and normal spear thrust with one stab per new tap.
// Jab3 uses Captain's vacant DC slot. It is never entered by holding A.
scope AchillesFlurry {
    stab:
    Moveset.END_HITBOXES()
    Moveset.WAIT(2)
    Moveset.SFX(0x44)
    Moveset.WAIT(1)
    Moveset.HITBOX(16,0,0,0,-413,0,76,1,1,3,0,0,1,10,0,36,74,5,1)
    Moveset.HITBOX(16,1,0,0,-252,0,123,1,1,2,0,0,1,10,0,36,74,5,1)
    Moveset.HITBOX(16,2,0,0,-26,0,123,1,1,2,0,0,1,10,0,36,74,5,1)
    Moveset.HITBOX(16,3,0,0,201,0,123,1,1,2,0,0,1,10,0,36,74,5,1)
    Moveset.WAIT(3)
    Moveset.END_HITBOXES()
    Moveset.END()

    scope main_: {
        lw t0,0x84(a0)
        // Ignore the press that entered this status. Buffer one subsequent
        // edge across extension and hit pause. This flag is local to the FP.
        lwc1 f4,0x78(a0)
        mtc1 r0,f6
        c.le.s f4,f6
        nop
        bc1t _normal
        nop
        lhu t1,0x1BE(t0)
        lhu t2,0x1B4(t0)
        and t1,t1,t2
        lw t2,0x188(t0)
        or t2,t2,t1
        beqz t2,_normal
        sw t2,0x188(t0)
        lui t1,0x4100 // 8, spear drawn back
        mtc1 t1,f6
        c.lt.s f4,f6
        nop
        bc1t _normal
        nop
        lui t1,0x4140 // close at 12 so the last thrust can settle
        mtc1 t1,f6
        c.lt.s f4,f6
        nop
        bc1f _normal
        nop
        addiu sp,sp,-0x20
        sw ra,0x1C(sp)
        lli a1,0xDC
        or a2,r0,r0
        lui a3,0x3F80
        jal 0x800E6F24
        sw r0,0x10(sp)
        lw ra,0x1C(sp)
        jr ra
        addiu sp,sp,0x20
        _normal:
        j 0x800D94C4
        nop
    }
}
Character.edit_action_parameters(ACHILLES, 0xDC, File.ACHILLES_ANIM_JAB_2, AchillesFlurry.stab, 0x1)
Character.edit_action(ACHILLES, 0xDC, 0x4, AchillesFlurry.main_, 0, 0x800D8BB4, 0x800DDF44)
