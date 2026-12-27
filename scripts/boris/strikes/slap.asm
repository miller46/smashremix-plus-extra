// Final Down B choice. Both statuses run a single authored melee script.
// End on landing or a broken floor so a change of surface cannot hit twice.
scope BorisSlap {
    scope main_: {
        lwc1    f4, 0x0078(a0)
        mtc1    r0, f6
        c.le.s  f4, f6
        nop
        bc1t    _done
        nop
        jr      ra
        nop
        _done:
        j       0x800DEE54
        nop
    }
}
Character.edit_action_parameters(BORIS, 0xEC, File.BORIS_ANIM_SLAP, BorisMeleeData.SLAP_moveset, 0x00000001)
Character.edit_action_parameters(BORIS, 0xED, File.BORIS_ANIM_SLAP, BorisMeleeData.SLAP_moveset, 0x00000001)
Character.edit_action(BORIS, 0xEC, 0x12, BorisSlap.main_, 0, 0x800D8BB4, 0x800DDF44)
Character.edit_action(BORIS, 0xED, 0x12, BorisSlap.main_, 0, 0x800D90E0, 0x800DE978)
