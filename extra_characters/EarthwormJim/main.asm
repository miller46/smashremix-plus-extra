scope EarthwormJimSounds {
}
// Native26 suit. The three special inputs are local to Jim.
include "./falcon_runtime.asm"
scope EarthwormJim {
include "./Specials.asm"
Character.edit_action_parameters(EARTHWORMJIM,0xE4,File.EARTHWORMJIM_ANIM_NSP_GROUND,JimB.quiet,0x1)
Character.edit_action(EARTHWORMJIM,0xE4,0x12,JimB.main_,0,JimB.physics_,JimB.map_)
Character.table_patch_start(ground_nsp,Character.id.EARTHWORMJIM,4)
dw JimB.gun_g_
OS.patch_end()
Character.edit_action_parameters(EARTHWORMJIM,0xE5,File.EARTHWORMJIM_ANIM_NSP_AIR,JimB.quiet,0x1)
Character.edit_action(EARTHWORMJIM,0xE5,0x12,JimB.main_,0,JimB.physics_,JimB.map_)
Character.table_patch_start(air_nsp,Character.id.EARTHWORMJIM,4)
dw JimB.gun_a_
OS.patch_end()
Character.edit_action_parameters(EARTHWORMJIM,0xE6,File.EARTHWORMJIM_ANIM_DSP_GROUND,JimB.whip,0x1)
Character.edit_action(EARTHWORMJIM,0xE6,0x12,JimB.main_,0,JimB.physics_,JimB.map_)
Character.table_patch_start(ground_dsp,Character.id.EARTHWORMJIM,4)
dw JimB.whip_g_
OS.patch_end()
Character.edit_action_parameters(EARTHWORMJIM,0xE7,File.EARTHWORMJIM_ANIM_DSP_AIR,JimB.whip,0x1)
Character.edit_action(EARTHWORMJIM,0xE7,0x12,JimB.main_,0,JimB.physics_,JimB.map_)
Character.table_patch_start(air_dsp,Character.id.EARTHWORMJIM,4)
dw JimB.whip_a_
OS.patch_end()
Character.edit_action_parameters(EARTHWORMJIM,0xEB,File.EARTHWORMJIM_ANIM_USP_GROUND,JimB.rotor,0x1)
Character.edit_action(EARTHWORMJIM,0xEB,0x12,JimB.main_,0,JimB.physics_,JimB.map_)
Character.table_patch_start(ground_usp,Character.id.EARTHWORMJIM,4)
dw JimB.spin_g_
OS.patch_end()
Character.edit_action_parameters(EARTHWORMJIM,0xEE,File.EARTHWORMJIM_ANIM_USP_AIR,JimB.rotor,0x1)
Character.edit_action(EARTHWORMJIM,0xEE,0x12,JimB.main_,0,JimB.physics_,JimB.map_)
Character.table_patch_start(air_usp,Character.id.EARTHWORMJIM,4)
dw JimB.spin_a_
OS.patch_end()
Character.edit_action_parameters(EARTHWORMJIM,0x3A,File.EARTHWORMJIM_ANIM_FALL_SPECIAL,JimB.quiet,0x1)
Character.edit_action_parameters(EARTHWORMJIM,0x3B,File.EARTHWORMJIM_ANIM_LANDING_SPECIAL,JimB.quiet,0x1)
include "./EarthwormJimMotions.asm"
include "./EarthwormJimAirMotions.asm"
include "./EarthwormJimAttacks.asm"
include "./EarthwormJimCombat.asm"
include "./EarthwormJimGrabs.asm"
include "./EarthwormJimDash.asm"
include "./EarthwormJimTaunt.asm"
include "./menus_data.asm"
include "./EarthwormJimEntrance.asm"
Character.edit_action_parameters(EARTHWORMJIM,Action.Crouch,File.EARTHWORMJIM_ANIM_CROUCH,-1,0x1)
Character.edit_action_parameters(EARTHWORMJIM,Action.CrouchIdle,File.EARTHWORMJIM_ANIM_CROUCH_IDLE,-1,0x1)
Character.edit_action_parameters(EARTHWORMJIM,Action.CrouchEnd,File.EARTHWORMJIM_ANIM_CROUCH_END,-1,0x1)
Character.table_patch_start(crowd_chant_fgm, Character.id.EARTHWORMJIM, 0x2)
dh 0x02B7
OS.patch_end()
}

include "./JimSuits.asm"
Character.set_default_costumes(Character.id.EARTHWORMJIM, 0, 1, 2, 3, 1, 0, 2)
Teams.add_team_costume(YELLOW, EARTHWORMJIM, 3)
Character.set_costume_shield_colors(EARTHWORMJIM, BLUE, RED, GREEN, YELLOW, BLUE, RED, GREEN, YELLOW)
