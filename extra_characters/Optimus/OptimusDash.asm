// Keep native C0 update/interrupt/physics/map; add owned mixed TransN tree.
include "./dash_data.asm"
Character.edit_action_parameters(OPTIMUS,0xC0,File.OPTIMUS_ANIM_DASH_ATTACK,OptimusDashData.dash_attack,0x40000001)
