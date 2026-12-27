// Keep native C0 update/interrupt/physics/map; add owned mixed TransN tree.
include "./dash_data.asm"
Character.edit_action_parameters(CARTMAN,0xC0,File.CARTMAN_ANIM_DASH_ATTACK,CartmanDashData.dash_attack,0x40000001)
