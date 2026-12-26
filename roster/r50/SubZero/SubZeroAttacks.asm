// Held high punches share the native two jab statuses.
include "./attacks_data.asm"
Character.edit_action_parameters(SUBZERO,Action.Jab1,File.SUBZERO_ANIM_JAB_1,SubZeroAttacksData.jab_1,0x1)
Character.edit_action_parameters(SUBZERO,Action.Jab2,File.SUBZERO_ANIM_JAB_2,SubZeroAttacksData.jab_2,0x1)
Character.edit_action_parameters(SUBZERO,Action.FTiltHigh,File.SUBZERO_ANIM_FTILT_HIGH,SubZeroAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(SUBZERO,Action.FTiltMidHigh,File.SUBZERO_ANIM_FTILT_HIGH,SubZeroAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(SUBZERO,Action.FTilt,File.SUBZERO_ANIM_FTILT,SubZeroAttacksData.ftilt,0x1)
Character.edit_action_parameters(SUBZERO,Action.FTiltMidLow,File.SUBZERO_ANIM_FTILT_LOW,SubZeroAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(SUBZERO,Action.FTiltLow,File.SUBZERO_ANIM_FTILT_LOW,SubZeroAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(SUBZERO,Action.UTilt,File.SUBZERO_ANIM_UTILT,SubZeroAttacksData.utilt,0x1)
Character.edit_action_parameters(SUBZERO,Action.DTilt,File.SUBZERO_ANIM_DTILT,SubZeroAttacksData.dtilt,0x1)
Character.table_patch_start(jab_3,Character.id.SUBZERO,4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab,Character.id.SUBZERO,4)
dw Character.rapid_jab.DISABLED
OS.patch_end()

scope SubZeroHighPunch {
    scope main_: {
        lw t0,0x84(a0)
        beqz t0,_end
        nop
        lw t1,4(t0)
        bne t1,a0,_end
        nop
        lw t1,8(t0)
        lli t2,Character.id.SUBZERO
        bne t1,t2,_end
        nop
        lw t1,0x24(t0)
        addiu t1,t1,-Action.Jab1
        sltiu t2,t1,2
        beqz t2,_end
        nop
        lw t2,0x14C(t0)
        bnez t2,_ordinary
        nop
        lhu t2,0x1BC(t0) // held buttons
        lhu t3,0x1B4(t0) // attack mask
        and t2,t2,t3
        beqz t2,_ordinary
        nop
        bnez t1,_cross
        nop
        lw t2,0x180(t0) // first punch combo marker
        beqz t2,_ordinary
        nop
        j 0x8014EAD8 // Jab2
        nop
        _cross:
        lwc1 f4,0x78(a0)
        lli t2,10
        mtc1 t2,f6
        cvt.s.w f6,f6
        c.lt.s f4,f6
        nop
        bc1t _ordinary
        nop
        j 0x8014EA44 // Jab1
        nop
        _ordinary:
        bnez t1,_second
        nop
        j 0x8014E7B0 // native Jab1, including buffered taps
        nop
        _second:
        j 0x8014E824
        nop
        _end:
        jr ra
        nop
    }
}
