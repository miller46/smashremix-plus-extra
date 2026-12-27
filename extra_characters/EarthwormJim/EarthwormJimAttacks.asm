// Original finite punch/kick A group. Common native attack input and kinetics remain.
include "./attacks_data.asm"
scope EarthwormJimAttacks {
    scope inactive_main_: {
        lw t0,0x84(a0)
        lw t1,8(t0)
        lli t2,Character.id.EARTHWORMJIM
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
Character.edit_action_parameters(EARTHWORMJIM,Action.Jab1,File.EARTHWORMJIM_ANIM_JAB_1,EarthwormJimAttacksData.jab_1,0x1)
Character.edit_action_parameters(EARTHWORMJIM,Action.Jab2,File.EARTHWORMJIM_ANIM_JAB_2,EarthwormJimAttacksData.jab_2,0x1)
Character.edit_action_parameters(EARTHWORMJIM,Action.FTiltHigh,File.EARTHWORMJIM_ANIM_FTILT_HIGH,EarthwormJimAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(EARTHWORMJIM,Action.FTiltMidHigh,File.EARTHWORMJIM_ANIM_FTILT_HIGH,EarthwormJimAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(EARTHWORMJIM,Action.FTilt,File.EARTHWORMJIM_ANIM_FTILT,EarthwormJimAttacksData.ftilt,0x1)
Character.edit_action_parameters(EARTHWORMJIM,Action.FTiltMidLow,File.EARTHWORMJIM_ANIM_FTILT_LOW,EarthwormJimAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(EARTHWORMJIM,Action.FTiltLow,File.EARTHWORMJIM_ANIM_FTILT_LOW,EarthwormJimAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(EARTHWORMJIM,Action.UTilt,File.EARTHWORMJIM_ANIM_UTILT,EarthwormJimAttacksData.utilt,0x1)
Character.edit_action_parameters(EARTHWORMJIM,Action.DTilt,File.EARTHWORMJIM_ANIM_DTILT,EarthwormJimAttacksData.dtilt,0x1)
Character.table_patch_start(jab_3,Character.id.EARTHWORMJIM,4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab,Character.id.EARTHWORMJIM,4)
dw Character.rapid_jab.DISABLED
OS.patch_end()
Character.edit_action_parameters(EARTHWORMJIM,0xDC,File.EARTHWORMJIM_ANIM_JAB_2,EarthwormJimAttacksData.inactive,0x1)
Character.edit_action(EARTHWORMJIM,0xDC,0x12,EarthwormJimAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(EARTHWORMJIM,0xDD,File.EARTHWORMJIM_ANIM_JAB_2,EarthwormJimAttacksData.inactive,0x1)
Character.edit_action(EARTHWORMJIM,0xDD,0x12,EarthwormJimAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(EARTHWORMJIM,0xDE,File.EARTHWORMJIM_ANIM_JAB_2,EarthwormJimAttacksData.inactive,0x1)
Character.edit_action(EARTHWORMJIM,0xDE,0x12,EarthwormJimAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(EARTHWORMJIM,0xDF,File.EARTHWORMJIM_ANIM_JAB_2,EarthwormJimAttacksData.inactive,0x1)
Character.edit_action(EARTHWORMJIM,0xDF,0x12,EarthwormJimAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
