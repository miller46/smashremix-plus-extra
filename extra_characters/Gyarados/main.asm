scope GyaradosSounds {
}
include "./falcon_runtime.asm"
include "./inherited_bank.asm"
include "./moves_data.asm"
include "./GyaradosSpecials.asm"
include "./beam.asm"
include "./GyaradosRecovery.asm"
include "./GyaradosAttacks.asm"
include "./GyaradosCombat.asm"
include "./GyaradosGrabs.asm"
include "./dash_data.asm"
include "./motions_data.asm"
include "./air_motions_data.asm"
include "./taunt_data.asm"
include "./menus_data.asm"
include "./arrival_data.asm"
Character.edit_action_parameters(GYARADOS, Action.Idle, File.GYARADOS_ANIM_IDLE, GyaradosMenuData.quiet, 0x1)
Character.edit_action_parameters(GYARADOS, 0xE4, File.GYARADOS_ANIM_RAGE_GROUND, GyaradosSpecials.fire_moveset, 0x1)
Character.edit_action_parameters(GYARADOS, 0xE5, File.GYARADOS_ANIM_RAGE_AIR, GyaradosSpecials.fire_moveset, 0x1)
Character.edit_action_parameters(GYARADOS, 0xE6, File.GYARADOS_ANIM_BEAM_GROUND, GyaradosBeam.burst, 0x1)
Character.edit_action_parameters(GYARADOS, 0xE7, File.GYARADOS_ANIM_BEAM_AIR, GyaradosBeam.burst, 0x1)
Character.edit_action(GYARADOS, 0xE4, 0x12, GyaradosSpecials.throw_main_, 0, GyaradosSpecials.physics_, GyaradosSpecials.collision_)
Character.edit_action(GYARADOS, 0xE5, 0x12, GyaradosSpecials.throw_main_, 0, GyaradosSpecials.physics_, GyaradosSpecials.collision_)
Character.edit_action(GYARADOS, 0xE6, 0x12, GyaradosSpecials.beam_main_, 0, GyaradosSpecials.physics_, GyaradosSpecials.collision_)
Character.edit_action(GYARADOS, 0xE7, 0x12, GyaradosSpecials.beam_main_, 0, GyaradosSpecials.physics_, GyaradosSpecials.collision_)
Character.table_patch_start(ground_nsp, Character.id.GYARADOS, 4)
dw GyaradosSpecials.throw_ground_
OS.patch_end()
Character.table_patch_start(air_nsp, Character.id.GYARADOS, 4)
dw GyaradosSpecials.throw_air_
OS.patch_end()
Character.table_patch_start(ground_dsp, Character.id.GYARADOS, 4)
dw GyaradosSpecials.beam_ground_
OS.patch_end()
Character.table_patch_start(air_dsp, Character.id.GYARADOS, 4)
dw GyaradosSpecials.beam_air_
OS.patch_end()
// Mute the inherited crowd chant. The name call is assigned in config.yaml.
Character.table_patch_start(crowd_chant_fgm, Character.id.GYARADOS, 0x2)
dh 0x02B7
OS.patch_end()
