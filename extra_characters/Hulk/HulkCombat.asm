// Existing native optional charge, common air physics/landing and finite own poses.
include "./combat_data.asm"
scope HulkCombat {
    OS.align(4)
    charge_frames:
    db 10,8,8,0
    ChargeSmashAttacks.set_charged_smash_attacks(Character.id.HULK,charge_frames)
}
Character.edit_action_parameters(HULK,Action.FSmashHigh,File.HULK_ANIM_FSMASH,HulkCombatData.fsmash,0x1)
Character.edit_action_parameters(HULK,Action.FSmashMidHigh,File.HULK_ANIM_FSMASH,HulkCombatData.fsmash,0x1)
Character.edit_action_parameters(HULK,Action.FSmash,File.HULK_ANIM_FSMASH,HulkCombatData.fsmash,0x1)
Character.edit_action_parameters(HULK,Action.FSmashMidLow,File.HULK_ANIM_FSMASH,HulkCombatData.fsmash,0x1)
Character.edit_action_parameters(HULK,Action.FSmashLow,File.HULK_ANIM_FSMASH,HulkCombatData.fsmash,0x1)
Character.edit_action_parameters(HULK,Action.USmash,File.HULK_ANIM_USMASH,HulkCombatData.usmash,0x1)
Character.edit_action_parameters(HULK,Action.DSmash,File.HULK_ANIM_DSMASH,HulkCombatData.dsmash,0x1)
Character.edit_action_parameters(HULK,Action.AttackAirN,File.HULK_ANIM_NAIR,HulkCombatData.nair,0x1)
Character.edit_action_parameters(HULK,Action.LandingAirN,File.HULK_ANIM_LANDING_NAIR,HulkCombatData.landing_nair,0x1)
Character.edit_action_parameters(HULK,Action.AttackAirF,File.HULK_ANIM_FAIR,HulkCombatData.fair,0x1)
Character.edit_action_parameters(HULK,Action.LandingAirF,File.HULK_ANIM_LANDING_FAIR,HulkCombatData.landing_fair,0x1)
Character.edit_action_parameters(HULK,Action.AttackAirB,File.HULK_ANIM_BAIR,HulkCombatData.bair,0x1)
Character.edit_action_parameters(HULK,Action.LandingAirB,File.HULK_ANIM_LANDING_BAIR,HulkCombatData.landing_bair,0x1)
Character.edit_action_parameters(HULK,Action.AttackAirU,File.HULK_ANIM_UAIR,HulkCombatData.uair,0x1)
Character.edit_action_parameters(HULK,Action.LandingAirU,File.HULK_ANIM_LANDING_UAIR,HulkCombatData.landing_uair,0x1)
Character.edit_action_parameters(HULK,Action.AttackAirD,File.HULK_ANIM_DAIR,HulkCombatData.dair,0x1)
Character.edit_action_parameters(HULK,Action.LandingAirD,File.HULK_ANIM_LANDING_DAIR,HulkCombatData.landing_dair,0x1)
