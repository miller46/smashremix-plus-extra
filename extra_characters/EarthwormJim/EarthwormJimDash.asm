// Keep native C0 update/interrupt/physics/map; add owned mixed TransN tree.
include "./dash_data.asm"
Character.edit_action_parameters(EARTHWORMJIM,0xC0,File.EARTHWORMJIM_ANIM_DASH_ATTACK,EarthwormJimDashData.dash_attack,0x40000001)
