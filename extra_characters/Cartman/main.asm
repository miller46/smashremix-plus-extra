// Cartman uses the native 26 joint skeleton and his own special dispatch.
include "./falcon_runtime.asm"
scope Cartman {
include "./CartmanMotions.asm"
include "./CartmanAirMotions.asm"
include "./CartmanAttacks.asm"
include "./CartmanCombat.asm"
include "./CartmanGrabs.asm"
include "./CartmanDash.asm"
include "./CartmanTaunt.asm"
include "./menus_data.asm"
include "./CartmanEntrance.asm"
Character.edit_action_parameters(CARTMAN,Action.Crouch,File.CARTMAN_ANIM_CROUCH,-1,0x1)
Character.edit_action_parameters(CARTMAN,Action.CrouchIdle,File.CARTMAN_ANIM_CROUCH_IDLE,-1,0x1)
Character.edit_action_parameters(CARTMAN,Action.CrouchEnd,File.CARTMAN_ANIM_CROUCH_END,-1,0x1)
Character.table_patch_start(crowd_chant_fgm, Character.id.CARTMAN, 0x2)
dh 0x02B7
OS.patch_end()
}
include "./moves_data.asm"
include "./CartmanSpecial.asm"
include "./CartmanSky.asm"
Character.edit_action_parameters(CARTMAN,0xE4,File.CARTMAN_ANIM_NSP_GROUND,CartmanMovesData.nsp_ground,0x1)
Character.edit_action(CARTMAN,0xE4,0x12,CartmanSpecial.main_,0,CartmanSpecial.physics_,CartmanSpecial.collision_)
Character.table_patch_start(ground_nsp,Character.id.CARTMAN,4)
dw CartmanSpecial.baton_ground_
OS.patch_end()
Character.edit_action_parameters(CARTMAN,0xE5,File.CARTMAN_ANIM_NSP_AIR,CartmanMovesData.nsp_air,0x1)
Character.edit_action(CARTMAN,0xE5,0x12,CartmanSpecial.main_,0,CartmanSpecial.physics_,CartmanSpecial.collision_)
Character.table_patch_start(air_nsp,Character.id.CARTMAN,4)
dw CartmanSpecial.baton_air_
OS.patch_end()
Character.edit_action_parameters(CARTMAN,0xEB,File.CARTMAN_ANIM_USP_GROUND,CartmanMovesData.usp_ground,0x1)
Character.edit_action(CARTMAN,0xEB,0x13,CartmanSky.main_,0,CartmanSpecial.physics_,CartmanSky.collision_)
Character.table_patch_start(ground_usp,Character.id.CARTMAN,4)
dw CartmanSky.ground_
OS.patch_end()
Character.edit_action_parameters(CARTMAN,0xEE,File.CARTMAN_ANIM_USP_AIR,CartmanMovesData.usp_air,0x1)
Character.edit_action(CARTMAN,0xEE,0x13,CartmanSky.main_,0,CartmanSpecial.physics_,CartmanSky.collision_)
Character.table_patch_start(air_usp,Character.id.CARTMAN,4)
dw CartmanSky.air_
OS.patch_end()
Character.edit_action_parameters(CARTMAN,0xE6,File.CARTMAN_ANIM_DSP_GROUND,CartmanMovesData.dsp_ground,0x1)
Character.edit_action(CARTMAN,0xE6,0x14,CartmanSpecial.main_,0,CartmanSpecial.physics_,CartmanSpecial.collision_)
Character.table_patch_start(ground_dsp,Character.id.CARTMAN,4)
dw CartmanSpecial.bulk_ground_
OS.patch_end()
Character.edit_action_parameters(CARTMAN,0xE7,File.CARTMAN_ANIM_DSP_AIR,CartmanMovesData.dsp_air,0x1)
Character.edit_action(CARTMAN,0xE7,0x14,CartmanSpecial.main_,0,CartmanSpecial.physics_,CartmanSpecial.collision_)
Character.table_patch_start(air_dsp,Character.id.CARTMAN,4)
dw CartmanSpecial.bulk_air_
OS.patch_end()
Character.edit_action_parameters(CARTMAN,0x3A,File.CARTMAN_ANIM_FALL_SPECIAL,-1,0x1)
Character.edit_action_parameters(CARTMAN,0x3B,File.CARTMAN_ANIM_LANDING_SPECIAL,-1,0x1)
include "./suits.asm"
Character.set_default_costumes(Character.id.CARTMAN, 0, 1, 2, 3, 0, 1, 2)
Teams.add_team_costume(YELLOW, CARTMAN, 3)
Character.set_costume_shield_colors(CARTMAN, RED, BLUE, GREEN, YELLOW, RED, BLUE, GREEN, YELLOW)
