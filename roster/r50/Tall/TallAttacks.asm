// Original finite punch/kick A group. Common native attack input and kinetics remain.
include "./attacks_data.asm"
scope TallAttacks {
    scope inactive_main_: {
        lw t0,0x84(a0)
        lw t1,8(t0)
        lli t2,Character.id.TALL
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
Character.edit_action_parameters(TALL,Action.Jab1,File.TALL_ANIM_JAB_1,TallAttacksData.jab_1,0x1)
Character.edit_action_parameters(TALL,Action.Jab2,File.TALL_ANIM_JAB_2,TallAttacksData.jab_2,0x1)
Character.edit_action_parameters(TALL,Action.FTiltHigh,File.TALL_ANIM_FTILT_HIGH,TallAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(TALL,Action.FTiltMidHigh,File.TALL_ANIM_FTILT_HIGH,TallAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(TALL,Action.FTilt,File.TALL_ANIM_FTILT,TallAttacksData.ftilt,0x1)
Character.edit_action_parameters(TALL,Action.FTiltMidLow,File.TALL_ANIM_FTILT_LOW,TallAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(TALL,Action.FTiltLow,File.TALL_ANIM_FTILT_LOW,TallAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(TALL,Action.UTilt,File.TALL_ANIM_UTILT,TallAttacksData.utilt,0x1)
Character.edit_action_parameters(TALL,Action.DTilt,File.TALL_ANIM_DTILT,TallAttacksData.dtilt,0x1)
Character.table_patch_start(jab_3,Character.id.TALL,4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab,Character.id.TALL,4)
dw Character.rapid_jab.DISABLED
OS.patch_end()
Character.edit_action_parameters(TALL,0xDC,File.TALL_ANIM_JAB_2,TallAttacksData.inactive,0x1)
Character.edit_action(TALL,0xDC,0x12,TallAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(TALL,0xDD,File.TALL_ANIM_JAB_2,TallAttacksData.inactive,0x1)
Character.edit_action(TALL,0xDD,0x12,TallAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(TALL,0xDE,File.TALL_ANIM_JAB_2,TallAttacksData.inactive,0x1)
Character.edit_action(TALL,0xDE,0x12,TallAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(TALL,0xDF,File.TALL_ANIM_JAB_2,TallAttacksData.inactive,0x1)
Character.edit_action(TALL,0xDF,0x12,TallAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
