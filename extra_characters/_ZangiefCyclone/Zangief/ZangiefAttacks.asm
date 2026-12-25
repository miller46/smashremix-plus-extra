// Original finite punch/kick A group. Common native attack input and kinetics remain.
include "./attacks_data.asm"
scope ZangiefAttacks {
    scope inactive_main_: {
        lw t0,0x84(a0)
        lw t1,8(t0)
        lli t2,Character.id.ZANGIEF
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
Character.edit_action_parameters(ZANGIEF,Action.Jab1,File.ZANGIEF_ANIM_JAB_1,ZangiefAttacksData.jab_1,0x1)
Character.edit_action_parameters(ZANGIEF,Action.Jab2,File.ZANGIEF_ANIM_JAB_2,ZangiefAttacksData.jab_2,0x1)
Character.edit_action_parameters(ZANGIEF,Action.FTiltHigh,File.ZANGIEF_ANIM_FTILT_HIGH,ZangiefAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(ZANGIEF,Action.FTiltMidHigh,File.ZANGIEF_ANIM_FTILT_HIGH,ZangiefAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(ZANGIEF,Action.FTilt,File.ZANGIEF_ANIM_FTILT,ZangiefAttacksData.ftilt,0x1)
Character.edit_action_parameters(ZANGIEF,Action.FTiltMidLow,File.ZANGIEF_ANIM_FTILT_LOW,ZangiefAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(ZANGIEF,Action.FTiltLow,File.ZANGIEF_ANIM_FTILT_LOW,ZangiefAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(ZANGIEF,Action.UTilt,File.ZANGIEF_ANIM_UTILT,ZangiefAttacksData.utilt,0x1)
Character.edit_action_parameters(ZANGIEF,Action.DTilt,File.ZANGIEF_ANIM_DTILT,ZangiefAttacksData.dtilt,0x1)
Character.table_patch_start(jab_3,Character.id.ZANGIEF,4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab,Character.id.ZANGIEF,4)
dw Character.rapid_jab.DISABLED
OS.patch_end()
Character.edit_action_parameters(ZANGIEF,0xDC,File.ZANGIEF_ANIM_JAB_2,ZangiefAttacksData.inactive,0x1)
Character.edit_action(ZANGIEF,0xDC,0x12,ZangiefAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(ZANGIEF,0xDD,File.ZANGIEF_ANIM_JAB_2,ZangiefAttacksData.inactive,0x1)
Character.edit_action(ZANGIEF,0xDD,0x12,ZangiefAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(ZANGIEF,0xDE,File.ZANGIEF_ANIM_JAB_2,ZangiefAttacksData.inactive,0x1)
Character.edit_action(ZANGIEF,0xDE,0x12,ZangiefAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(ZANGIEF,0xDF,File.ZANGIEF_ANIM_JAB_2,ZangiefAttacksData.inactive,0x1)
Character.edit_action(ZANGIEF,0xDF,0x12,ZangiefAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
