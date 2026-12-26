// Keep native C0 update/interrupt/physics/map; add owned mixed TransN tree.
include "./dash_data.asm"
Character.edit_action_parameters(STOUT,0xC0,File.STOUT_ANIM_DASH_ATTACK,StoutDashData.dash_attack,0x40000001)
