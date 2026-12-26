// Human moves are installed per fighter. Keep inherited special dispatch and shield.
include "./falcon_runtime.asm"
scope Stout {
include "./StoutMotions.asm"
include "./StoutAirMotions.asm"
include "./StoutAttacks.asm"
include "./StoutCombat.asm"
include "./StoutGrabs.asm"
include "./StoutDash.asm"
include "./StoutTaunt.asm"
include "./menus_data.asm"
include "./StoutEntrance.asm"
Character.edit_action_parameters(STOUT,Action.Crouch,File.STOUT_ANIM_CROUCH,-1,0x1)
Character.edit_action_parameters(STOUT,Action.CrouchIdle,File.STOUT_ANIM_CROUCH_IDLE,-1,0x1)
Character.edit_action_parameters(STOUT,Action.CrouchEnd,File.STOUT_ANIM_CROUCH_END,-1,0x1)
Character.table_patch_start(crowd_chant_fgm, Character.id.STOUT, 0x2)
dh 0x02B7
OS.patch_end()
}
