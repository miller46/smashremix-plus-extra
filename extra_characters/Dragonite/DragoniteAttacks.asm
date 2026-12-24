include "./attacks_data.asm"
Character.edit_action_parameters(DRAGONITE,Action.Jab1,File.DRAGONITE_ANIM_JAB_1,DragoniteAttacksData.jab_1,0x1)
Character.edit_action_parameters(DRAGONITE,Action.Jab2,File.DRAGONITE_ANIM_JAB_2,DragoniteAttacksData.jab_2,0x1)
Character.edit_action_parameters(DRAGONITE,Action.FTiltHigh,File.DRAGONITE_ANIM_FTILT_HIGH,DragoniteAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(DRAGONITE,Action.FTiltMidHigh,File.DRAGONITE_ANIM_FTILT_MID_HIGH,DragoniteAttacksData.ftilt_mid_high,0x1)
Character.edit_action_parameters(DRAGONITE,Action.FTilt,File.DRAGONITE_ANIM_FTILT,DragoniteAttacksData.ftilt,0x1)
Character.edit_action_parameters(DRAGONITE,Action.FTiltMidLow,File.DRAGONITE_ANIM_FTILT_MID_LOW,DragoniteAttacksData.ftilt_mid_low,0x1)
Character.edit_action_parameters(DRAGONITE,Action.FTiltLow,File.DRAGONITE_ANIM_FTILT_LOW,DragoniteAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(DRAGONITE,Action.UTilt,File.DRAGONITE_ANIM_UTILT,DragoniteAttacksData.utilt,0x1)
Character.edit_action_parameters(DRAGONITE,Action.DTilt,File.DRAGONITE_ANIM_DTILT,DragoniteAttacksData.dtilt,0x1)
Character.table_patch_start(jab_3,Character.id.DRAGONITE,4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab,Character.id.DRAGONITE,4)
dw Character.rapid_jab.DISABLED
OS.patch_end()
