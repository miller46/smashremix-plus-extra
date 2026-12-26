// Existing native optional charge, common air physics/landing and finite own poses.
include "./combat_data.asm"
scope CoreCombat {
    OS.align(4)
    charge_frames:
    db 10,8,8,0
    ChargeSmashAttacks.set_charged_smash_attacks(Character.id.CORE,charge_frames)
}
Character.edit_action_parameters(CORE,Action.FSmashHigh,File.CORE_ANIM_FSMASH,CoreCombatData.fsmash,0x1)
Character.edit_action_parameters(CORE,Action.FSmashMidHigh,File.CORE_ANIM_FSMASH,CoreCombatData.fsmash,0x1)
Character.edit_action_parameters(CORE,Action.FSmash,File.CORE_ANIM_FSMASH,CoreCombatData.fsmash,0x1)
Character.edit_action_parameters(CORE,Action.FSmashMidLow,File.CORE_ANIM_FSMASH,CoreCombatData.fsmash,0x1)
Character.edit_action_parameters(CORE,Action.FSmashLow,File.CORE_ANIM_FSMASH,CoreCombatData.fsmash,0x1)
Character.edit_action_parameters(CORE,Action.USmash,File.CORE_ANIM_USMASH,CoreCombatData.usmash,0x1)
Character.edit_action_parameters(CORE,Action.DSmash,File.CORE_ANIM_DSMASH,CoreCombatData.dsmash,0x1)
Character.edit_action_parameters(CORE,Action.AttackAirN,File.CORE_ANIM_NAIR,CoreCombatData.nair,0x1)
Character.edit_action_parameters(CORE,Action.LandingAirN,File.CORE_ANIM_LANDING_NAIR,CoreCombatData.landing_nair,0x1)
Character.edit_action_parameters(CORE,Action.AttackAirF,File.CORE_ANIM_FAIR,CoreCombatData.fair,0x1)
Character.edit_action_parameters(CORE,Action.LandingAirF,File.CORE_ANIM_LANDING_FAIR,CoreCombatData.landing_fair,0x1)
Character.edit_action_parameters(CORE,Action.AttackAirB,File.CORE_ANIM_BAIR,CoreCombatData.bair,0x1)
Character.edit_action_parameters(CORE,Action.LandingAirB,File.CORE_ANIM_LANDING_BAIR,CoreCombatData.landing_bair,0x1)
Character.edit_action_parameters(CORE,Action.AttackAirU,File.CORE_ANIM_UAIR,CoreCombatData.uair,0x1)
Character.edit_action_parameters(CORE,Action.LandingAirU,File.CORE_ANIM_LANDING_UAIR,CoreCombatData.landing_uair,0x1)
Character.edit_action_parameters(CORE,Action.AttackAirD,File.CORE_ANIM_DAIR,CoreCombatData.dair,0x1)
Character.edit_action_parameters(CORE,Action.LandingAirD,File.CORE_ANIM_LANDING_DAIR,CoreCombatData.landing_dair,0x1)
