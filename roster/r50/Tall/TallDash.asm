// Keep native C0 update/interrupt/physics/map; add owned mixed TransN tree.
include "./dash_data.asm"
Character.edit_action_parameters(TALL,0xC0,File.TALL_ANIM_DASH_ATTACK,TallDashData.dash_attack,0x40000001)
