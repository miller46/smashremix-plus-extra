// Keep native C0 update/interrupt/physics/map; add owned mixed TransN tree.
include "./dash_data.asm"
Character.edit_action_parameters(ZANGIEF,0xC0,File.ZANGIEF_ANIM_DASH_ATTACK,ZangiefDashData.dash_attack,0x40000001)
