// A04. Native common actions, one follow-up, C0 hidden displacement.
include "./attacks_data.asm"
Character.edit_action_parameters(ACHILLES, 0xBE, File.ACHILLES_ANIM_JAB_1, AchillesAttacksData.jab_1, 0x1)
Character.edit_action_parameters(ACHILLES, 0xBF, File.ACHILLES_ANIM_JAB_2, AchillesAttacksData.jab_2, 0x1)
Character.edit_action_parameters(ACHILLES, 0xC0, File.ACHILLES_ANIM_DASH_ATTACK, AchillesAttacksData.dash_attack, 0x40000001)
Character.edit_action_parameters(ACHILLES, 0xC1, File.ACHILLES_ANIM_FTILT_HIGH, AchillesAttacksData.ftilt_high, 0x1)
Character.edit_action_parameters(ACHILLES, 0xC2, File.ACHILLES_ANIM_FTILT_MID_HIGH, AchillesAttacksData.ftilt_mid_high, 0x1)
Character.edit_action_parameters(ACHILLES, 0xC3, File.ACHILLES_ANIM_FTILT, AchillesAttacksData.ftilt, 0x1)
Character.edit_action_parameters(ACHILLES, 0xC4, File.ACHILLES_ANIM_FTILT_MID_LOW, AchillesAttacksData.ftilt_mid_low, 0x1)
Character.edit_action_parameters(ACHILLES, 0xC5, File.ACHILLES_ANIM_FTILT_LOW, AchillesAttacksData.ftilt_low, 0x1)
Character.edit_action_parameters(ACHILLES, 0xC7, File.ACHILLES_ANIM_UTILT, AchillesAttacksData.utilt, 0x1)
Character.edit_action_parameters(ACHILLES, 0xC9, File.ACHILLES_ANIM_DTILT, AchillesAttacksData.dtilt, 0x1)
Character.table_patch_start(jab_3, Character.id.ACHILLES, 4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab, Character.id.ACHILLES, 4)
dw Character.rapid_jab.DISABLED
OS.patch_end()
