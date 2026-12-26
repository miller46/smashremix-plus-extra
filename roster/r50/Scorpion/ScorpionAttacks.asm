// Held high punches share the native two jab statuses.
include "./attacks_data.asm"
scope ScorpionAttacks {
    scope inactive_main_: {
        lw t0,0x84(a0)
        lw t1,8(t0)
        lli t2,Character.id.SCORPION
        bne t1,t2,_end
        nop
        lw t1,4(t0)
        bne t1,a0,_end
        nop
        lw t1,0x24(t0)
        addiu t1,t1,-0xDC
        sltiu t1,t1,4
        beqz t1,_end
        nop
        j 0x800DEE54
        nop
        _end:
        jr ra
        nop
    }
}
Character.edit_action_parameters(SCORPION,Action.Jab1,File.SCORPION_ANIM_JAB_1,ScorpionAttacksData.jab_1,0x1)
Character.edit_action_parameters(SCORPION,Action.Jab2,File.SCORPION_ANIM_JAB_2,ScorpionAttacksData.jab_2,0x1)
Character.edit_action_parameters(SCORPION,Action.FTiltHigh,File.SCORPION_ANIM_FTILT_HIGH,ScorpionAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(SCORPION,Action.FTiltMidHigh,File.SCORPION_ANIM_FTILT_HIGH,ScorpionAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(SCORPION,Action.FTilt,File.SCORPION_ANIM_FTILT,ScorpionAttacksData.ftilt,0x1)
Character.edit_action_parameters(SCORPION,Action.FTiltMidLow,File.SCORPION_ANIM_FTILT_LOW,ScorpionAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(SCORPION,Action.FTiltLow,File.SCORPION_ANIM_FTILT_LOW,ScorpionAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(SCORPION,Action.UTilt,File.SCORPION_ANIM_UTILT,ScorpionAttacksData.utilt,0x1)
Character.edit_action_parameters(SCORPION,Action.DTilt,File.SCORPION_ANIM_DTILT,ScorpionAttacksData.dtilt,0x1)
Character.table_patch_start(jab_3,Character.id.SCORPION,4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab,Character.id.SCORPION,4)
dw Character.rapid_jab.DISABLED
OS.patch_end()
Character.edit_action_parameters(SCORPION,0xDC,File.SCORPION_ANIM_JAB_2,ScorpionAttacksData.inactive,0x1)
Character.edit_action(SCORPION,0xDC,0x12,ScorpionAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(SCORPION,0xDD,File.SCORPION_ANIM_JAB_2,ScorpionAttacksData.inactive,0x1)
Character.edit_action(SCORPION,0xDD,0x12,ScorpionAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(SCORPION,0xDE,File.SCORPION_ANIM_JAB_2,ScorpionAttacksData.inactive,0x1)
Character.edit_action(SCORPION,0xDE,0x12,ScorpionAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(SCORPION,0xDF,File.SCORPION_ANIM_JAB_2,ScorpionAttacksData.inactive,0x1)
Character.edit_action(SCORPION,0xDF,0x12,ScorpionAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)

scope ScorpionHighPunch {
    scope main_: {
        lw t0,0x84(a0)
        beqz t0,_end
        nop
        lw t1,4(t0)
        bne t1,a0,_end
        nop
        lw t1,8(t0)
        lli t2,Character.id.SCORPION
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
