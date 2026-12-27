// Original finite punch/kick A group. Common native attack input and kinetics remain.
include "./attacks_data.asm"
scope CartmanAttacks {
    scope inactive_main_: {
        lw t0,0x84(a0)
        lw t1,8(t0)
        lli t2,Character.id.CARTMAN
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
Character.edit_action_parameters(CARTMAN,Action.Jab1,File.CARTMAN_ANIM_JAB_1,CartmanAttacksData.jab_1,0x1)
Character.edit_action_parameters(CARTMAN,Action.Jab2,File.CARTMAN_ANIM_JAB_2,CartmanAttacksData.jab_2,0x1)
Character.edit_action_parameters(CARTMAN,Action.FTiltHigh,File.CARTMAN_ANIM_FTILT_HIGH,CartmanAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(CARTMAN,Action.FTiltMidHigh,File.CARTMAN_ANIM_FTILT_HIGH,CartmanAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(CARTMAN,Action.FTilt,File.CARTMAN_ANIM_FTILT,CartmanAttacksData.ftilt,0x1)
Character.edit_action_parameters(CARTMAN,Action.FTiltMidLow,File.CARTMAN_ANIM_FTILT_LOW,CartmanAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(CARTMAN,Action.FTiltLow,File.CARTMAN_ANIM_FTILT_LOW,CartmanAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(CARTMAN,Action.UTilt,File.CARTMAN_ANIM_UTILT,CartmanAttacksData.utilt,0x1)
Character.edit_action_parameters(CARTMAN,Action.DTilt,File.CARTMAN_ANIM_DTILT,CartmanAttacksData.dtilt,0x1)
Character.table_patch_start(jab_3,Character.id.CARTMAN,4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab,Character.id.CARTMAN,4)
dw Character.rapid_jab.DISABLED
OS.patch_end()
Character.edit_action_parameters(CARTMAN,0xDC,File.CARTMAN_ANIM_JAB_2,CartmanAttacksData.inactive,0x1)
Character.edit_action(CARTMAN,0xDC,0x12,CartmanAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(CARTMAN,0xDD,File.CARTMAN_ANIM_JAB_2,CartmanAttacksData.inactive,0x1)
Character.edit_action(CARTMAN,0xDD,0x12,CartmanAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(CARTMAN,0xDE,File.CARTMAN_ANIM_JAB_2,CartmanAttacksData.inactive,0x1)
Character.edit_action(CARTMAN,0xDE,0x12,CartmanAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(CARTMAN,0xDF,File.CARTMAN_ANIM_JAB_2,CartmanAttacksData.inactive,0x1)
Character.edit_action(CARTMAN,0xDF,0x12,CartmanAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
