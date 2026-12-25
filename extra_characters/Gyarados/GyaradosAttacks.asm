include "./attacks_data.asm"
Character.edit_action_parameters(GYARADOS,Action.Jab1,File.GYARADOS_ANIM_JAB_1,GyaradosAttacksData.jab_1,0x1)
Character.edit_action_parameters(GYARADOS,Action.Jab2,File.GYARADOS_ANIM_JAB_2,GyaradosAttacksData.jab_2,0x1)
Character.edit_action_parameters(GYARADOS,Action.FTiltHigh,File.GYARADOS_ANIM_FTILT_HIGH,GyaradosAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(GYARADOS,Action.FTiltMidHigh,File.GYARADOS_ANIM_FTILT_MID_HIGH,GyaradosAttacksData.ftilt_mid_high,0x1)
Character.edit_action_parameters(GYARADOS,Action.FTilt,File.GYARADOS_ANIM_FTILT,GyaradosAttacksData.ftilt,0x1)
Character.edit_action_parameters(GYARADOS,Action.FTiltMidLow,File.GYARADOS_ANIM_FTILT_MID_LOW,GyaradosAttacksData.ftilt_mid_low,0x1)
Character.edit_action_parameters(GYARADOS,Action.FTiltLow,File.GYARADOS_ANIM_FTILT_LOW,GyaradosAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(GYARADOS,Action.UTilt,File.GYARADOS_ANIM_UTILT,GyaradosAttacksData.utilt,0x1)
Character.edit_action_parameters(GYARADOS,Action.DTilt,File.GYARADOS_ANIM_DTILT,GyaradosAttacksData.dtilt,0x1)
Character.table_patch_start(jab_3,Character.id.GYARADOS,4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab,Character.id.GYARADOS,4)
dw Character.rapid_jab.DISABLED
OS.patch_end()
