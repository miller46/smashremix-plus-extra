scope KamekSounds {
}
include "./falcon_runtime.asm"
include "./inherited_bank.asm"
include "./moves_data.asm"
include "./KamekSpecials.asm"
include "./hex.asm"
include "./KamekRecovery.asm"
include "./KamekAttacks.asm"
include "./KamekCombat.asm"
include "./KamekGrabs.asm"
include "./dash_data.asm"
include "./motions_data.asm"
include "./air_motions_data.asm"
include "./taunt_data.asm"
include "./menus_data.asm"
include "./arrival_data.asm"
Character.edit_action_parameters(KAMEK, Action.Idle, File.KAMEK_ANIM_IDLE, -1, 0x1)
Character.edit_action_parameters(KAMEK, 0xE4, File.KAMEK_ANIM_GLYPH_GROUND, KamekSpecials.empty_moveset, 0x1)
Character.edit_action_parameters(KAMEK, 0xE5, File.KAMEK_ANIM_GLYPH_AIR, KamekSpecials.empty_moveset, 0x1)
Character.edit_action_parameters(KAMEK, 0xE6, File.KAMEK_ANIM_HEX_GROUND, KamekHex.burst, 0x1)
Character.edit_action_parameters(KAMEK, 0xE7, File.KAMEK_ANIM_HEX_AIR, KamekHex.burst, 0x1)
Character.edit_action(KAMEK, 0xE4, 0x12, KamekSpecials.throw_main_, 0, KamekSpecials.physics_, KamekSpecials.collision_)
Character.edit_action(KAMEK, 0xE5, 0x12, KamekSpecials.throw_main_, 0, KamekSpecials.physics_, KamekSpecials.collision_)
Character.edit_action(KAMEK, 0xE6, 0x12, KamekSpecials.hex_main_, 0, KamekSpecials.physics_, KamekSpecials.collision_)
Character.edit_action(KAMEK, 0xE7, 0x12, KamekSpecials.hex_main_, 0, KamekSpecials.physics_, KamekSpecials.collision_)
Character.table_patch_start(ground_nsp, Character.id.KAMEK, 4)
dw KamekSpecials.throw_ground_
OS.patch_end()
Character.table_patch_start(air_nsp, Character.id.KAMEK, 4)
dw KamekSpecials.throw_air_
OS.patch_end()
Character.table_patch_start(ground_dsp, Character.id.KAMEK, 4)
dw KamekSpecials.hex_ground_
OS.patch_end()
Character.table_patch_start(air_dsp, Character.id.KAMEK, 4)
dw KamekSpecials.hex_air_
OS.patch_end()
// Mute the inherited crowd chant. The name call is assigned in config.yaml.
Character.table_patch_start(crowd_chant_fgm, Character.id.KAMEK, 0x2)
dh 0x02B7
OS.patch_end()
