// Original finite punch/kick A group. Common native attack input and kinetics remain.
include "./attacks_data.asm"
scope StoutAttacks {
    scope inactive_main_: {
        lw t0,0x84(a0)
        lw t1,8(t0)
        lli t2,Character.id.STOUT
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
Character.edit_action_parameters(STOUT,Action.Jab1,File.STOUT_ANIM_JAB_1,StoutAttacksData.jab_1,0x1)
Character.edit_action_parameters(STOUT,Action.Jab2,File.STOUT_ANIM_JAB_2,StoutAttacksData.jab_2,0x1)
Character.edit_action_parameters(STOUT,Action.FTiltHigh,File.STOUT_ANIM_FTILT_HIGH,StoutAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(STOUT,Action.FTiltMidHigh,File.STOUT_ANIM_FTILT_HIGH,StoutAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(STOUT,Action.FTilt,File.STOUT_ANIM_FTILT,StoutAttacksData.ftilt,0x1)
Character.edit_action_parameters(STOUT,Action.FTiltMidLow,File.STOUT_ANIM_FTILT_LOW,StoutAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(STOUT,Action.FTiltLow,File.STOUT_ANIM_FTILT_LOW,StoutAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(STOUT,Action.UTilt,File.STOUT_ANIM_UTILT,StoutAttacksData.utilt,0x1)
Character.edit_action_parameters(STOUT,Action.DTilt,File.STOUT_ANIM_DTILT,StoutAttacksData.dtilt,0x1)
Character.table_patch_start(jab_3,Character.id.STOUT,4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab,Character.id.STOUT,4)
dw Character.rapid_jab.DISABLED
OS.patch_end()
Character.edit_action_parameters(STOUT,0xDC,File.STOUT_ANIM_JAB_2,StoutAttacksData.inactive,0x1)
Character.edit_action(STOUT,0xDC,0x12,StoutAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(STOUT,0xDD,File.STOUT_ANIM_JAB_2,StoutAttacksData.inactive,0x1)
Character.edit_action(STOUT,0xDD,0x12,StoutAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(STOUT,0xDE,File.STOUT_ANIM_JAB_2,StoutAttacksData.inactive,0x1)
Character.edit_action(STOUT,0xDE,0x12,StoutAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(STOUT,0xDF,File.STOUT_ANIM_JAB_2,StoutAttacksData.inactive,0x1)
Character.edit_action(STOUT,0xDF,0x12,StoutAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
