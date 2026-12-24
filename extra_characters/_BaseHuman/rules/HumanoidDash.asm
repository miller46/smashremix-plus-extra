// Keep native C0 update/interrupt/physics/map; add owned mixed TransN tree.
include "./dash_data.asm"
Character.edit_action_parameters(HUMANOID,0xC0,File.HUMANOID_ANIM_DASH_ATTACK,HumanoidDashData.dash_attack,0x40000001)
