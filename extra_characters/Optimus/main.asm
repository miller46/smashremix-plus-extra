// Native shield and item compatibility, dedicated specials and panel selection.
include "./falcon_runtime.asm"
scope Optimus {
include "./OptimusMotions.asm"
include "./OptimusAirMotions.asm"
include "./OptimusAttacks.asm"
include "./OptimusCombat.asm"
include "./OptimusGrabs.asm"
include "./OptimusDash.asm"
include "./OptimusTaunt.asm"
include "./menus_data.asm"
include "./OptimusEntrance.asm"
Character.edit_action_parameters(OPTIMUS,Action.Crouch,File.OPTIMUS_ANIM_CROUCH,-1,0x1)
Character.edit_action_parameters(OPTIMUS,Action.CrouchIdle,File.OPTIMUS_ANIM_CROUCH_IDLE,-1,0x1)
Character.edit_action_parameters(OPTIMUS,Action.CrouchEnd,File.OPTIMUS_ANIM_CROUCH_END,-1,0x1)
Character.table_patch_start(crowd_chant_fgm, Character.id.OPTIMUS, 0x2)
dh 0x02B7
OS.patch_end()
}

include "./Prime.asm"
include "./PrimeLook.asm"
