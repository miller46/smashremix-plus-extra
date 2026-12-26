// Existing native optional charge, common air physics/landing and finite own poses.
include "./combat_data.asm"
scope TallCombat {
    OS.align(4)
    charge_frames:
    db 10,8,8,0
    ChargeSmashAttacks.set_charged_smash_attacks(Character.id.TALL,charge_frames)
}
Character.edit_action_parameters(TALL,Action.FSmashHigh,File.TALL_ANIM_FSMASH,TallCombatData.fsmash,0x1)
Character.edit_action_parameters(TALL,Action.FSmashMidHigh,File.TALL_ANIM_FSMASH,TallCombatData.fsmash,0x1)
Character.edit_action_parameters(TALL,Action.FSmash,File.TALL_ANIM_FSMASH,TallCombatData.fsmash,0x1)
Character.edit_action_parameters(TALL,Action.FSmashMidLow,File.TALL_ANIM_FSMASH,TallCombatData.fsmash,0x1)
Character.edit_action_parameters(TALL,Action.FSmashLow,File.TALL_ANIM_FSMASH,TallCombatData.fsmash,0x1)
Character.edit_action_parameters(TALL,Action.USmash,File.TALL_ANIM_USMASH,TallCombatData.usmash,0x1)
Character.edit_action_parameters(TALL,Action.DSmash,File.TALL_ANIM_DSMASH,TallCombatData.dsmash,0x1)
Character.edit_action_parameters(TALL,Action.AttackAirN,File.TALL_ANIM_NAIR,TallCombatData.nair,0x1)
Character.edit_action_parameters(TALL,Action.LandingAirN,File.TALL_ANIM_LANDING_NAIR,TallCombatData.landing_nair,0x1)
Character.edit_action_parameters(TALL,Action.AttackAirF,File.TALL_ANIM_FAIR,TallCombatData.fair,0x1)
Character.edit_action_parameters(TALL,Action.LandingAirF,File.TALL_ANIM_LANDING_FAIR,TallCombatData.landing_fair,0x1)
Character.edit_action_parameters(TALL,Action.AttackAirB,File.TALL_ANIM_BAIR,TallCombatData.bair,0x1)
Character.edit_action_parameters(TALL,Action.LandingAirB,File.TALL_ANIM_LANDING_BAIR,TallCombatData.landing_bair,0x1)
Character.edit_action_parameters(TALL,Action.AttackAirU,File.TALL_ANIM_UAIR,TallCombatData.uair,0x1)
Character.edit_action_parameters(TALL,Action.LandingAirU,File.TALL_ANIM_LANDING_UAIR,TallCombatData.landing_uair,0x1)
Character.edit_action_parameters(TALL,Action.AttackAirD,File.TALL_ANIM_DAIR,TallCombatData.dair,0x1)
Character.edit_action_parameters(TALL,Action.LandingAirD,File.TALL_ANIM_LANDING_DAIR,TallCombatData.landing_dair,0x1)
