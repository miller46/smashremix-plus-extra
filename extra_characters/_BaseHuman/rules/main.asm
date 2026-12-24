// Human moves are installed per fighter. Keep inherited special dispatch and shield.
include "./falcon_runtime.asm"
scope Humanoid {
include "./HumanoidMotions.asm"
include "./HumanoidAirMotions.asm"
include "./HumanoidAttacks.asm"
include "./HumanoidCombat.asm"
include "./HumanoidGrabs.asm"
include "./HumanoidDash.asm"
include "./HumanoidTaunt.asm"
include "./menus_data.asm"
include "./HumanoidEntrance.asm"
Character.edit_action_parameters(HUMANOID,Action.Crouch,File.HUMANOID_ANIM_CROUCH,-1,0x1)
Character.edit_action_parameters(HUMANOID,Action.CrouchIdle,File.HUMANOID_ANIM_CROUCH_IDLE,-1,0x1)
Character.edit_action_parameters(HUMANOID,Action.CrouchEnd,File.HUMANOID_ANIM_CROUCH_END,-1,0x1)
Character.table_patch_start(crowd_chant_fgm, Character.id.HUMANOID, 0x2)
dh 0x02B7
OS.patch_end()
}
