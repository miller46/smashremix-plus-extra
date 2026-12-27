// Keep native C0 update/interrupt/physics/map; add owned mixed TransN tree.
include "./dash_data.asm"
Character.edit_action_parameters(HULK,0xC0,File.HULK_ANIM_DASH_ATTACK,HulkDashData.dash_attack,0x40000001)
