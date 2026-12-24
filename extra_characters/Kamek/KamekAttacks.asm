include "./attacks_data.asm"
Character.edit_action_parameters(KAMEK,Action.Jab1,File.KAMEK_ANIM_JAB_1,KamekAttacksData.jab_1,0x1)
Character.edit_action_parameters(KAMEK,Action.Jab2,File.KAMEK_ANIM_JAB_2,KamekAttacksData.jab_2,0x1)
Character.edit_action_parameters(KAMEK,Action.FTiltHigh,File.KAMEK_ANIM_FTILT_HIGH,KamekAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(KAMEK,Action.FTiltMidHigh,File.KAMEK_ANIM_FTILT_MID_HIGH,KamekAttacksData.ftilt_mid_high,0x1)
Character.edit_action_parameters(KAMEK,Action.FTilt,File.KAMEK_ANIM_FTILT,KamekAttacksData.ftilt,0x1)
Character.edit_action_parameters(KAMEK,Action.FTiltMidLow,File.KAMEK_ANIM_FTILT_MID_LOW,KamekAttacksData.ftilt_mid_low,0x1)
Character.edit_action_parameters(KAMEK,Action.FTiltLow,File.KAMEK_ANIM_FTILT_LOW,KamekAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(KAMEK,Action.UTilt,File.KAMEK_ANIM_UTILT,KamekAttacksData.utilt,0x1)
Character.edit_action_parameters(KAMEK,Action.DTilt,File.KAMEK_ANIM_DTILT,KamekAttacksData.dtilt,0x1)
Character.table_patch_start(jab_3,Character.id.KAMEK,4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab,Character.id.KAMEK,4)
dw Character.rapid_jab.DISABLED
OS.patch_end()
