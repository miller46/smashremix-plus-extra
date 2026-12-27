// Hulk uses the native 26 joint skeleton and his own special dispatch.
include "./falcon_runtime.asm"
scope Hulk {
include "./HulkMotions.asm"
include "./HulkAirMotions.asm"
include "./HulkAttacks.asm"
include "./HulkCombat.asm"
include "./HulkGrabs.asm"
include "./HulkDash.asm"
include "./HulkTaunt.asm"
include "./menus_data.asm"
include "./HulkEntrance.asm"
Character.edit_action_parameters(HULK,Action.Crouch,File.HULK_ANIM_CROUCH,-1,0x1)
Character.edit_action_parameters(HULK,Action.CrouchIdle,File.HULK_ANIM_CROUCH_IDLE,-1,0x1)
Character.edit_action_parameters(HULK,Action.CrouchEnd,File.HULK_ANIM_CROUCH_END,-1,0x1)
Character.table_patch_start(crowd_chant_fgm, Character.id.HULK, 0x2)
dh 0x02B7
OS.patch_end()
}
include "./moves_data.asm"
include "./HulkSpecial.asm"
include "./HulkSky.asm"
Character.edit_action_parameters(HULK,0xE4,File.HULK_ANIM_NSP_GROUND,HulkMovesData.nsp_ground,0x1)
Character.edit_action(HULK,0xE4,0x12,HulkSpecial.main_,0,HulkSpecial.physics_,HulkSpecial.collision_)
Character.table_patch_start(ground_nsp,Character.id.HULK,4)
dw HulkSpecial.clap_ground_
OS.patch_end()
Character.edit_action_parameters(HULK,0xE5,File.HULK_ANIM_NSP_AIR,HulkMovesData.nsp_air,0x1)
Character.edit_action(HULK,0xE5,0x12,HulkSpecial.main_,0,HulkSpecial.physics_,HulkSpecial.collision_)
Character.table_patch_start(air_nsp,Character.id.HULK,4)
dw HulkSpecial.clap_air_
OS.patch_end()
Character.edit_action_parameters(HULK,0xEB,File.HULK_ANIM_USP_GROUND,HulkMovesData.usp_ground,0x1)
Character.edit_action(HULK,0xEB,0x13,HulkSky.main_,0,HulkSpecial.physics_,HulkSky.collision_)
Character.table_patch_start(ground_usp,Character.id.HULK,4)
dw HulkSky.ground_
OS.patch_end()
Character.edit_action_parameters(HULK,0xEE,File.HULK_ANIM_USP_AIR,HulkMovesData.usp_air,0x1)
Character.edit_action(HULK,0xEE,0x13,HulkSky.main_,0,HulkSpecial.physics_,HulkSky.collision_)
Character.table_patch_start(air_usp,Character.id.HULK,4)
dw HulkSky.air_
OS.patch_end()
Character.edit_action_parameters(HULK,0xE6,File.HULK_ANIM_DSP_GROUND,HulkMovesData.dsp_ground,0x1)
Character.edit_action(HULK,0xE6,0x14,HulkSpecial.main_,0,HulkSpecial.physics_,HulkSpecial.collision_)
Character.table_patch_start(ground_dsp,Character.id.HULK,4)
dw HulkSpecial.smash_ground_
OS.patch_end()
Character.edit_action_parameters(HULK,0xE7,File.HULK_ANIM_DSP_AIR,HulkMovesData.dsp_air,0x1)
Character.edit_action(HULK,0xE7,0x14,HulkSpecial.main_,0,HulkSpecial.physics_,HulkSpecial.collision_)
Character.table_patch_start(air_dsp,Character.id.HULK,4)
dw HulkSpecial.smash_air_
OS.patch_end()
Character.edit_action_parameters(HULK,0x3A,File.HULK_ANIM_FALL_SPECIAL,-1,0x1)
Character.edit_action_parameters(HULK,0x3B,File.HULK_ANIM_LANDING_SPECIAL,-1,0x1)
include "./suits.asm"
Character.set_default_costumes(Character.id.HULK, 0, 1, 2, 3, 1, 2, 0)
Teams.add_team_costume(YELLOW, HULK, 3)
Character.set_costume_shield_colors(HULK, GREEN, RED, BLUE, YELLOW, GREEN, RED, BLUE, YELLOW)
