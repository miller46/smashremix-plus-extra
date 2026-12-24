scope DragoniteSounds {
}
include "./falcon_runtime.asm"
include "./inherited_bank.asm"
include "./moves_data.asm"
include "./DragoniteSpecials.asm"
include "./beam.asm"
include "./DragoniteRecovery.asm"
include "./DragoniteAttacks.asm"
include "./DragoniteCombat.asm"
include "./DragoniteGrabs.asm"
include "./dash_data.asm"
include "./motions_data.asm"
include "./air_motions_data.asm"
include "./taunt_data.asm"
include "./menus_data.asm"
include "./arrival_data.asm"
Character.edit_action_parameters(DRAGONITE, Action.Idle, File.DRAGONITE_ANIM_IDLE, -1, 0x1)
Character.edit_action_parameters(DRAGONITE, 0xE4, File.DRAGONITE_ANIM_RAGE_GROUND, DragoniteSpecials.empty_moveset, 0x1)
Character.edit_action_parameters(DRAGONITE, 0xE5, File.DRAGONITE_ANIM_RAGE_AIR, DragoniteSpecials.empty_moveset, 0x1)
Character.edit_action_parameters(DRAGONITE, 0xE6, File.DRAGONITE_ANIM_BEAM_GROUND, DragoniteBeam.burst, 0x1)
Character.edit_action_parameters(DRAGONITE, 0xE7, File.DRAGONITE_ANIM_BEAM_AIR, DragoniteBeam.burst, 0x1)
Character.edit_action(DRAGONITE, 0xE4, 0x12, DragoniteSpecials.throw_main_, 0, DragoniteSpecials.physics_, DragoniteSpecials.collision_)
Character.edit_action(DRAGONITE, 0xE5, 0x12, DragoniteSpecials.throw_main_, 0, DragoniteSpecials.physics_, DragoniteSpecials.collision_)
Character.edit_action(DRAGONITE, 0xE6, 0x12, DragoniteSpecials.beam_main_, 0, DragoniteSpecials.physics_, DragoniteSpecials.collision_)
Character.edit_action(DRAGONITE, 0xE7, 0x12, DragoniteSpecials.beam_main_, 0, DragoniteSpecials.physics_, DragoniteSpecials.collision_)
Character.table_patch_start(ground_nsp, Character.id.DRAGONITE, 4)
dw DragoniteSpecials.throw_ground_
OS.patch_end()
Character.table_patch_start(air_nsp, Character.id.DRAGONITE, 4)
dw DragoniteSpecials.throw_air_
OS.patch_end()
Character.table_patch_start(ground_dsp, Character.id.DRAGONITE, 4)
dw DragoniteSpecials.beam_ground_
OS.patch_end()
Character.table_patch_start(air_dsp, Character.id.DRAGONITE, 4)
dw DragoniteSpecials.beam_air_
OS.patch_end()
// Mute the inherited crowd chant. The name call is assigned in config.yaml.
Character.table_patch_start(crowd_chant_fgm, Character.id.DRAGONITE, 0x2)
dh 0x02B7
OS.patch_end()
