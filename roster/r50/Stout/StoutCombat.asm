// Existing native optional charge, common air physics/landing and finite own poses.
include "./combat_data.asm"
scope StoutCombat {
    OS.align(4)
    charge_frames:
    db 10,8,8,0
    ChargeSmashAttacks.set_charged_smash_attacks(Character.id.STOUT,charge_frames)
}
Character.edit_action_parameters(STOUT,Action.FSmashHigh,File.STOUT_ANIM_FSMASH,StoutCombatData.fsmash,0x1)
Character.edit_action_parameters(STOUT,Action.FSmashMidHigh,File.STOUT_ANIM_FSMASH,StoutCombatData.fsmash,0x1)
Character.edit_action_parameters(STOUT,Action.FSmash,File.STOUT_ANIM_FSMASH,StoutCombatData.fsmash,0x1)
Character.edit_action_parameters(STOUT,Action.FSmashMidLow,File.STOUT_ANIM_FSMASH,StoutCombatData.fsmash,0x1)
Character.edit_action_parameters(STOUT,Action.FSmashLow,File.STOUT_ANIM_FSMASH,StoutCombatData.fsmash,0x1)
Character.edit_action_parameters(STOUT,Action.USmash,File.STOUT_ANIM_USMASH,StoutCombatData.usmash,0x1)
Character.edit_action_parameters(STOUT,Action.DSmash,File.STOUT_ANIM_DSMASH,StoutCombatData.dsmash,0x1)
Character.edit_action_parameters(STOUT,Action.AttackAirN,File.STOUT_ANIM_NAIR,StoutCombatData.nair,0x1)
Character.edit_action_parameters(STOUT,Action.LandingAirN,File.STOUT_ANIM_LANDING_NAIR,StoutCombatData.landing_nair,0x1)
Character.edit_action_parameters(STOUT,Action.AttackAirF,File.STOUT_ANIM_FAIR,StoutCombatData.fair,0x1)
Character.edit_action_parameters(STOUT,Action.LandingAirF,File.STOUT_ANIM_LANDING_FAIR,StoutCombatData.landing_fair,0x1)
Character.edit_action_parameters(STOUT,Action.AttackAirB,File.STOUT_ANIM_BAIR,StoutCombatData.bair,0x1)
Character.edit_action_parameters(STOUT,Action.LandingAirB,File.STOUT_ANIM_LANDING_BAIR,StoutCombatData.landing_bair,0x1)
Character.edit_action_parameters(STOUT,Action.AttackAirU,File.STOUT_ANIM_UAIR,StoutCombatData.uair,0x1)
Character.edit_action_parameters(STOUT,Action.LandingAirU,File.STOUT_ANIM_LANDING_UAIR,StoutCombatData.landing_uair,0x1)
Character.edit_action_parameters(STOUT,Action.AttackAirD,File.STOUT_ANIM_DAIR,StoutCombatData.dair,0x1)
Character.edit_action_parameters(STOUT,Action.LandingAirD,File.STOUT_ANIM_LANDING_DAIR,StoutCombatData.landing_dair,0x1)
