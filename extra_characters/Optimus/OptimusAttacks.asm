// Original finite punch/kick A group. Common native attack input and kinetics remain.
include "./attacks_data.asm"
scope OptimusAttacks {
    scope inactive_main_: {
        lw t0,0x84(a0)
        lw t1,8(t0)
        lli t2,Character.id.OPTIMUS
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
Character.edit_action_parameters(OPTIMUS,Action.Jab1,File.OPTIMUS_ANIM_JAB_1,OptimusAttacksData.jab_1,0x1)
Character.edit_action_parameters(OPTIMUS,Action.Jab2,File.OPTIMUS_ANIM_JAB_2,OptimusAttacksData.jab_2,0x1)
Character.edit_action_parameters(OPTIMUS,Action.FTiltHigh,File.OPTIMUS_ANIM_FTILT_HIGH,OptimusAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(OPTIMUS,Action.FTiltMidHigh,File.OPTIMUS_ANIM_FTILT_HIGH,OptimusAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(OPTIMUS,Action.FTilt,File.OPTIMUS_ANIM_FTILT,OptimusAttacksData.ftilt,0x1)
Character.edit_action_parameters(OPTIMUS,Action.FTiltMidLow,File.OPTIMUS_ANIM_FTILT_LOW,OptimusAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(OPTIMUS,Action.FTiltLow,File.OPTIMUS_ANIM_FTILT_LOW,OptimusAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(OPTIMUS,Action.UTilt,File.OPTIMUS_ANIM_UTILT,OptimusAttacksData.utilt,0x1)
Character.edit_action_parameters(OPTIMUS,Action.DTilt,File.OPTIMUS_ANIM_DTILT,OptimusAttacksData.dtilt,0x1)
Character.table_patch_start(jab_3,Character.id.OPTIMUS,4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab,Character.id.OPTIMUS,4)
dw Character.rapid_jab.DISABLED
OS.patch_end()
Character.edit_action_parameters(OPTIMUS,0xDC,File.OPTIMUS_ANIM_JAB_2,OptimusAttacksData.inactive,0x1)
Character.edit_action(OPTIMUS,0xDC,0x12,OptimusAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(OPTIMUS,0xDD,File.OPTIMUS_ANIM_JAB_2,OptimusAttacksData.inactive,0x1)
Character.edit_action(OPTIMUS,0xDD,0x12,OptimusAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(OPTIMUS,0xDE,File.OPTIMUS_ANIM_JAB_2,OptimusAttacksData.inactive,0x1)
Character.edit_action(OPTIMUS,0xDE,0x12,OptimusAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(OPTIMUS,0xDF,File.OPTIMUS_ANIM_JAB_2,OptimusAttacksData.inactive,0x1)
Character.edit_action(OPTIMUS,0xDF,0x12,OptimusAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
