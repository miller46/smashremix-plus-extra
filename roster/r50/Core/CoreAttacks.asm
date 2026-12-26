// Original finite punch/kick A group. Common native attack input and kinetics remain.
include "./attacks_data.asm"
scope CoreAttacks {
    scope inactive_main_: {
        lw t0,0x84(a0)
        lw t1,8(t0)
        lli t2,Character.id.CORE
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
Character.edit_action_parameters(CORE,Action.Jab1,File.CORE_ANIM_JAB_1,CoreAttacksData.jab_1,0x1)
Character.edit_action_parameters(CORE,Action.Jab2,File.CORE_ANIM_JAB_2,CoreAttacksData.jab_2,0x1)
Character.edit_action_parameters(CORE,Action.FTiltHigh,File.CORE_ANIM_FTILT_HIGH,CoreAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(CORE,Action.FTiltMidHigh,File.CORE_ANIM_FTILT_HIGH,CoreAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(CORE,Action.FTilt,File.CORE_ANIM_FTILT,CoreAttacksData.ftilt,0x1)
Character.edit_action_parameters(CORE,Action.FTiltMidLow,File.CORE_ANIM_FTILT_LOW,CoreAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(CORE,Action.FTiltLow,File.CORE_ANIM_FTILT_LOW,CoreAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(CORE,Action.UTilt,File.CORE_ANIM_UTILT,CoreAttacksData.utilt,0x1)
Character.edit_action_parameters(CORE,Action.DTilt,File.CORE_ANIM_DTILT,CoreAttacksData.dtilt,0x1)
Character.table_patch_start(jab_3,Character.id.CORE,4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab,Character.id.CORE,4)
dw Character.rapid_jab.DISABLED
OS.patch_end()
Character.edit_action_parameters(CORE,0xDC,File.CORE_ANIM_JAB_2,CoreAttacksData.inactive,0x1)
Character.edit_action(CORE,0xDC,0x12,CoreAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(CORE,0xDD,File.CORE_ANIM_JAB_2,CoreAttacksData.inactive,0x1)
Character.edit_action(CORE,0xDD,0x12,CoreAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(CORE,0xDE,File.CORE_ANIM_JAB_2,CoreAttacksData.inactive,0x1)
Character.edit_action(CORE,0xDE,0x12,CoreAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(CORE,0xDF,File.CORE_ANIM_JAB_2,CoreAttacksData.inactive,0x1)
Character.edit_action(CORE,0xDF,0x12,CoreAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
