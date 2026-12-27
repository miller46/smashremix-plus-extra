// Existing native optional charge, common air physics/landing and finite own poses.
include "./combat_data.asm"
scope CartmanCombat {
    OS.align(4)
    charge_frames:
    db 10,8,8,0
    ChargeSmashAttacks.set_charged_smash_attacks(Character.id.CARTMAN,charge_frames)
}
Character.edit_action_parameters(CARTMAN,Action.FSmashHigh,File.CARTMAN_ANIM_FSMASH,CartmanCombatData.fsmash,0x1)
Character.edit_action_parameters(CARTMAN,Action.FSmashMidHigh,File.CARTMAN_ANIM_FSMASH,CartmanCombatData.fsmash,0x1)
Character.edit_action_parameters(CARTMAN,Action.FSmash,File.CARTMAN_ANIM_FSMASH,CartmanCombatData.fsmash,0x1)
Character.edit_action_parameters(CARTMAN,Action.FSmashMidLow,File.CARTMAN_ANIM_FSMASH,CartmanCombatData.fsmash,0x1)
Character.edit_action_parameters(CARTMAN,Action.FSmashLow,File.CARTMAN_ANIM_FSMASH,CartmanCombatData.fsmash,0x1)
Character.edit_action_parameters(CARTMAN,Action.USmash,File.CARTMAN_ANIM_USMASH,CartmanCombatData.usmash,0x1)
Character.edit_action_parameters(CARTMAN,Action.DSmash,File.CARTMAN_ANIM_DSMASH,CartmanCombatData.dsmash,0x1)
Character.edit_action_parameters(CARTMAN,Action.AttackAirN,File.CARTMAN_ANIM_NAIR,CartmanCombatData.nair,0x1)
Character.edit_action_parameters(CARTMAN,Action.LandingAirN,File.CARTMAN_ANIM_LANDING_NAIR,CartmanCombatData.landing_nair,0x1)
Character.edit_action_parameters(CARTMAN,Action.AttackAirF,File.CARTMAN_ANIM_FAIR,CartmanCombatData.fair,0x1)
Character.edit_action_parameters(CARTMAN,Action.LandingAirF,File.CARTMAN_ANIM_LANDING_FAIR,CartmanCombatData.landing_fair,0x1)
Character.edit_action_parameters(CARTMAN,Action.AttackAirB,File.CARTMAN_ANIM_BAIR,CartmanCombatData.bair,0x1)
Character.edit_action_parameters(CARTMAN,Action.LandingAirB,File.CARTMAN_ANIM_LANDING_BAIR,CartmanCombatData.landing_bair,0x1)
Character.edit_action_parameters(CARTMAN,Action.AttackAirU,File.CARTMAN_ANIM_UAIR,CartmanCombatData.uair,0x1)
Character.edit_action_parameters(CARTMAN,Action.LandingAirU,File.CARTMAN_ANIM_LANDING_UAIR,CartmanCombatData.landing_uair,0x1)
Character.edit_action_parameters(CARTMAN,Action.AttackAirD,File.CARTMAN_ANIM_DAIR,CartmanCombatData.dair,0x1)
Character.edit_action_parameters(CARTMAN,Action.LandingAirD,File.CARTMAN_ANIM_LANDING_DAIR,CartmanCombatData.landing_dair,0x1)
