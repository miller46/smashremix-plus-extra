// Existing native optional charge, common air physics/landing and finite own poses.
include "./combat_data.asm"
scope ZangiefCombat {
    OS.align(4)
    charge_frames:
    db 10,8,8,0
    ChargeSmashAttacks.set_charged_smash_attacks(Character.id.ZANGIEF,charge_frames)
}
Character.edit_action_parameters(ZANGIEF,Action.FSmashHigh,File.ZANGIEF_ANIM_FSMASH_HIGH,ZangiefCombatData.fsmash,0x1)
Character.edit_action_parameters(ZANGIEF,Action.FSmashMidHigh,File.ZANGIEF_ANIM_FSMASH_HIGH,ZangiefCombatData.fsmash,0x1)
Character.edit_action_parameters(ZANGIEF,Action.FSmash,File.ZANGIEF_ANIM_FSMASH,ZangiefCombatData.fsmash,0x1)
Character.edit_action_parameters(ZANGIEF,Action.FSmashMidLow,File.ZANGIEF_ANIM_FSMASH_LOW,ZangiefCombatData.fsmash,0x1)
Character.edit_action_parameters(ZANGIEF,Action.FSmashLow,File.ZANGIEF_ANIM_FSMASH_LOW,ZangiefCombatData.fsmash,0x1)
Character.edit_action_parameters(ZANGIEF,Action.USmash,File.ZANGIEF_ANIM_USMASH,ZangiefCombatData.usmash,0x1)
Character.edit_action_parameters(ZANGIEF,Action.DSmash,File.ZANGIEF_ANIM_DSMASH,ZangiefCombatData.dsmash,0x1)
Character.edit_action_parameters(ZANGIEF,Action.AttackAirN,File.ZANGIEF_ANIM_NAIR,ZangiefCombatData.nair,0x1)
Character.edit_action_parameters(ZANGIEF,Action.LandingAirN,File.ZANGIEF_ANIM_LANDING_NAIR,ZangiefCombatData.landing_nair,0x1)
Character.edit_action_parameters(ZANGIEF,Action.AttackAirF,File.ZANGIEF_ANIM_FAIR,ZangiefCombatData.fair,0x1)
Character.edit_action_parameters(ZANGIEF,Action.LandingAirF,File.ZANGIEF_ANIM_LANDING_FAIR,ZangiefCombatData.landing_fair,0x1)
Character.edit_action_parameters(ZANGIEF,Action.AttackAirB,File.ZANGIEF_ANIM_BAIR,ZangiefCombatData.bair,0x1)
Character.edit_action_parameters(ZANGIEF,Action.LandingAirB,File.ZANGIEF_ANIM_LANDING_BAIR,ZangiefCombatData.landing_bair,0x1)
Character.edit_action_parameters(ZANGIEF,Action.AttackAirU,File.ZANGIEF_ANIM_UAIR,ZangiefCombatData.uair,0x1)
Character.edit_action_parameters(ZANGIEF,Action.LandingAirU,File.ZANGIEF_ANIM_LANDING_UAIR,ZangiefCombatData.landing_uair,0x1)
Character.edit_action_parameters(ZANGIEF,Action.AttackAirD,File.ZANGIEF_ANIM_DAIR,ZangiefCombatData.dair,0x1)
Character.edit_action_parameters(ZANGIEF,Action.LandingAirD,File.ZANGIEF_ANIM_LANDING_DAIR,ZangiefCombatData.landing_dair,0x1)
