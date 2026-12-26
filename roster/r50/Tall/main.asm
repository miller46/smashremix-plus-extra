// Human moves are installed per fighter. Keep inherited special dispatch and shield.
include "./falcon_runtime.asm"
scope Tall {
include "./TallMotions.asm"
include "./TallAirMotions.asm"
include "./TallAttacks.asm"
include "./TallCombat.asm"
include "./TallGrabs.asm"
include "./TallDash.asm"
include "./TallTaunt.asm"
include "./menus_data.asm"
include "./TallEntrance.asm"
Character.edit_action_parameters(TALL,Action.Crouch,File.TALL_ANIM_CROUCH,-1,0x1)
Character.edit_action_parameters(TALL,Action.CrouchIdle,File.TALL_ANIM_CROUCH_IDLE,-1,0x1)
Character.edit_action_parameters(TALL,Action.CrouchEnd,File.TALL_ANIM_CROUCH_END,-1,0x1)
Character.table_patch_start(crowd_chant_fgm, Character.id.TALL, 0x2)
dh 0x02B7
OS.patch_end()
}
