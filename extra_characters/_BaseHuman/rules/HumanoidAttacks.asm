// Original finite punch/kick A group. Common native attack input and kinetics remain.
include "./attacks_data.asm"
scope HumanoidAttacks {
    scope inactive_main_: {
        lw t0,0x84(a0)
        lw t1,8(t0)
        lli t2,Character.id.HUMANOID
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
Character.edit_action_parameters(HUMANOID,Action.Jab1,File.HUMANOID_ANIM_JAB_1,HumanoidAttacksData.jab_1,0x1)
Character.edit_action_parameters(HUMANOID,Action.Jab2,File.HUMANOID_ANIM_JAB_2,HumanoidAttacksData.jab_2,0x1)
Character.edit_action_parameters(HUMANOID,Action.FTiltHigh,File.HUMANOID_ANIM_FTILT_HIGH,HumanoidAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(HUMANOID,Action.FTiltMidHigh,File.HUMANOID_ANIM_FTILT_HIGH,HumanoidAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(HUMANOID,Action.FTilt,File.HUMANOID_ANIM_FTILT,HumanoidAttacksData.ftilt,0x1)
Character.edit_action_parameters(HUMANOID,Action.FTiltMidLow,File.HUMANOID_ANIM_FTILT_LOW,HumanoidAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(HUMANOID,Action.FTiltLow,File.HUMANOID_ANIM_FTILT_LOW,HumanoidAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(HUMANOID,Action.UTilt,File.HUMANOID_ANIM_UTILT,HumanoidAttacksData.utilt,0x1)
Character.edit_action_parameters(HUMANOID,Action.DTilt,File.HUMANOID_ANIM_DTILT,HumanoidAttacksData.dtilt,0x1)
Character.table_patch_start(jab_3,Character.id.HUMANOID,4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab,Character.id.HUMANOID,4)
dw Character.rapid_jab.DISABLED
OS.patch_end()
Character.edit_action_parameters(HUMANOID,0xDC,File.HUMANOID_ANIM_JAB_2,HumanoidAttacksData.inactive,0x1)
Character.edit_action(HUMANOID,0xDC,0x12,HumanoidAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(HUMANOID,0xDD,File.HUMANOID_ANIM_JAB_2,HumanoidAttacksData.inactive,0x1)
Character.edit_action(HUMANOID,0xDD,0x12,HumanoidAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(HUMANOID,0xDE,File.HUMANOID_ANIM_JAB_2,HumanoidAttacksData.inactive,0x1)
Character.edit_action(HUMANOID,0xDE,0x12,HumanoidAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(HUMANOID,0xDF,File.HUMANOID_ANIM_JAB_2,HumanoidAttacksData.inactive,0x1)
Character.edit_action(HUMANOID,0xDF,0x12,HumanoidAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
