// Human moves are installed per fighter. Keep inherited special dispatch and shield.
include "./falcon_runtime.asm"
scope Core {
include "./CoreMotions.asm"
include "./CoreAirMotions.asm"
include "./CoreAttacks.asm"
include "./CoreCombat.asm"
include "./CoreGrabs.asm"
include "./CoreDash.asm"
include "./CoreTaunt.asm"
include "./menus_data.asm"
include "./CoreEntrance.asm"
Character.edit_action_parameters(CORE,Action.Crouch,File.CORE_ANIM_CROUCH,-1,0x1)
Character.edit_action_parameters(CORE,Action.CrouchIdle,File.CORE_ANIM_CROUCH_IDLE,-1,0x1)
Character.edit_action_parameters(CORE,Action.CrouchEnd,File.CORE_ANIM_CROUCH_END,-1,0x1)
Character.table_patch_start(crowd_chant_fgm, Character.id.CORE, 0x2)
dh 0x02B7
OS.patch_end()
}
