// Original finite punch/kick A group. Common native attack input and kinetics remain.
include "./attacks_data.asm"
scope HulkAttacks {
    scope inactive_main_: {
        lw t0,0x84(a0)
        lw t1,8(t0)
        lli t2,Character.id.HULK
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
Character.edit_action_parameters(HULK,Action.Jab1,File.HULK_ANIM_JAB_1,HulkAttacksData.jab_1,0x1)
Character.edit_action_parameters(HULK,Action.Jab2,File.HULK_ANIM_JAB_2,HulkAttacksData.jab_2,0x1)
Character.edit_action_parameters(HULK,Action.FTiltHigh,File.HULK_ANIM_FTILT_HIGH,HulkAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(HULK,Action.FTiltMidHigh,File.HULK_ANIM_FTILT_HIGH,HulkAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(HULK,Action.FTilt,File.HULK_ANIM_FTILT,HulkAttacksData.ftilt,0x1)
Character.edit_action_parameters(HULK,Action.FTiltMidLow,File.HULK_ANIM_FTILT_LOW,HulkAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(HULK,Action.FTiltLow,File.HULK_ANIM_FTILT_LOW,HulkAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(HULK,Action.UTilt,File.HULK_ANIM_UTILT,HulkAttacksData.utilt,0x1)
Character.edit_action_parameters(HULK,Action.DTilt,File.HULK_ANIM_DTILT,HulkAttacksData.dtilt,0x1)
Character.table_patch_start(jab_3,Character.id.HULK,4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab,Character.id.HULK,4)
dw Character.rapid_jab.DISABLED
OS.patch_end()
Character.edit_action_parameters(HULK,0xDC,File.HULK_ANIM_JAB_2,HulkAttacksData.inactive,0x1)
Character.edit_action(HULK,0xDC,0x12,HulkAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(HULK,0xDD,File.HULK_ANIM_JAB_2,HulkAttacksData.inactive,0x1)
Character.edit_action(HULK,0xDD,0x12,HulkAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(HULK,0xDE,File.HULK_ANIM_JAB_2,HulkAttacksData.inactive,0x1)
Character.edit_action(HULK,0xDE,0x12,HulkAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(HULK,0xDF,File.HULK_ANIM_JAB_2,HulkAttacksData.inactive,0x1)
Character.edit_action(HULK,0xDF,0x12,HulkAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
