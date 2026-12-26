// Keep native C0 update/interrupt/physics/map; add owned mixed TransN tree.
include "./dash_data.asm"
Character.edit_action_parameters(CORE,0xC0,File.CORE_ANIM_DASH_ATTACK,CoreDashData.dash_attack,0x40000001)
