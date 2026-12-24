// Existing native optional charge, common air physics/landing and finite own poses.
include "./combat_data.asm"
scope HumanoidCombat {
    OS.align(4)
    charge_frames:
    db 10,8,8,0
    ChargeSmashAttacks.set_charged_smash_attacks(Character.id.HUMANOID,charge_frames)
}
Character.edit_action_parameters(HUMANOID,Action.FSmashHigh,File.HUMANOID_ANIM_FSMASH,HumanoidCombatData.fsmash,0x1)
Character.edit_action_parameters(HUMANOID,Action.FSmashMidHigh,File.HUMANOID_ANIM_FSMASH,HumanoidCombatData.fsmash,0x1)
Character.edit_action_parameters(HUMANOID,Action.FSmash,File.HUMANOID_ANIM_FSMASH,HumanoidCombatData.fsmash,0x1)
Character.edit_action_parameters(HUMANOID,Action.FSmashMidLow,File.HUMANOID_ANIM_FSMASH,HumanoidCombatData.fsmash,0x1)
Character.edit_action_parameters(HUMANOID,Action.FSmashLow,File.HUMANOID_ANIM_FSMASH,HumanoidCombatData.fsmash,0x1)
Character.edit_action_parameters(HUMANOID,Action.USmash,File.HUMANOID_ANIM_USMASH,HumanoidCombatData.usmash,0x1)
Character.edit_action_parameters(HUMANOID,Action.DSmash,File.HUMANOID_ANIM_DSMASH,HumanoidCombatData.dsmash,0x1)
Character.edit_action_parameters(HUMANOID,Action.AttackAirN,File.HUMANOID_ANIM_NAIR,HumanoidCombatData.nair,0x1)
Character.edit_action_parameters(HUMANOID,Action.LandingAirN,File.HUMANOID_ANIM_LANDING_NAIR,HumanoidCombatData.landing_nair,0x1)
Character.edit_action_parameters(HUMANOID,Action.AttackAirF,File.HUMANOID_ANIM_FAIR,HumanoidCombatData.fair,0x1)
Character.edit_action_parameters(HUMANOID,Action.LandingAirF,File.HUMANOID_ANIM_LANDING_FAIR,HumanoidCombatData.landing_fair,0x1)
Character.edit_action_parameters(HUMANOID,Action.AttackAirB,File.HUMANOID_ANIM_BAIR,HumanoidCombatData.bair,0x1)
Character.edit_action_parameters(HUMANOID,Action.LandingAirB,File.HUMANOID_ANIM_LANDING_BAIR,HumanoidCombatData.landing_bair,0x1)
Character.edit_action_parameters(HUMANOID,Action.AttackAirU,File.HUMANOID_ANIM_UAIR,HumanoidCombatData.uair,0x1)
Character.edit_action_parameters(HUMANOID,Action.LandingAirU,File.HUMANOID_ANIM_LANDING_UAIR,HumanoidCombatData.landing_uair,0x1)
Character.edit_action_parameters(HUMANOID,Action.AttackAirD,File.HUMANOID_ANIM_DAIR,HumanoidCombatData.dair,0x1)
Character.edit_action_parameters(HUMANOID,Action.LandingAirD,File.HUMANOID_ANIM_LANDING_DAIR,HumanoidCombatData.landing_dair,0x1)
