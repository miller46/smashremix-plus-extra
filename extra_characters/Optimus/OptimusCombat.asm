// Existing native optional charge, common air physics/landing and finite own poses.
include "./combat_data.asm"
scope OptimusCombat {
    OS.align(4)
    charge_frames:
    db 10,8,8,0
    ChargeSmashAttacks.set_charged_smash_attacks(Character.id.OPTIMUS,charge_frames)
}
Character.edit_action_parameters(OPTIMUS,Action.FSmashHigh,File.OPTIMUS_ANIM_FSMASH,OptimusCombatData.fsmash,0x1)
Character.edit_action_parameters(OPTIMUS,Action.FSmashMidHigh,File.OPTIMUS_ANIM_FSMASH,OptimusCombatData.fsmash,0x1)
Character.edit_action_parameters(OPTIMUS,Action.FSmash,File.OPTIMUS_ANIM_FSMASH,OptimusCombatData.fsmash,0x1)
Character.edit_action_parameters(OPTIMUS,Action.FSmashMidLow,File.OPTIMUS_ANIM_FSMASH,OptimusCombatData.fsmash,0x1)
Character.edit_action_parameters(OPTIMUS,Action.FSmashLow,File.OPTIMUS_ANIM_FSMASH,OptimusCombatData.fsmash,0x1)
Character.edit_action_parameters(OPTIMUS,Action.USmash,File.OPTIMUS_ANIM_USMASH,OptimusCombatData.usmash,0x1)
Character.edit_action_parameters(OPTIMUS,Action.DSmash,File.OPTIMUS_ANIM_DSMASH,OptimusCombatData.dsmash,0x1)
Character.edit_action_parameters(OPTIMUS,Action.AttackAirN,File.OPTIMUS_ANIM_NAIR,OptimusCombatData.nair,0x1)
Character.edit_action_parameters(OPTIMUS,Action.LandingAirN,File.OPTIMUS_ANIM_LANDING_NAIR,OptimusCombatData.landing_nair,0x1)
Character.edit_action_parameters(OPTIMUS,Action.AttackAirF,File.OPTIMUS_ANIM_FAIR,OptimusCombatData.fair,0x1)
Character.edit_action_parameters(OPTIMUS,Action.LandingAirF,File.OPTIMUS_ANIM_LANDING_FAIR,OptimusCombatData.landing_fair,0x1)
Character.edit_action_parameters(OPTIMUS,Action.AttackAirB,File.OPTIMUS_ANIM_BAIR,OptimusCombatData.bair,0x1)
Character.edit_action_parameters(OPTIMUS,Action.LandingAirB,File.OPTIMUS_ANIM_LANDING_BAIR,OptimusCombatData.landing_bair,0x1)
Character.edit_action_parameters(OPTIMUS,Action.AttackAirU,File.OPTIMUS_ANIM_UAIR,OptimusCombatData.uair,0x1)
Character.edit_action_parameters(OPTIMUS,Action.LandingAirU,File.OPTIMUS_ANIM_LANDING_UAIR,OptimusCombatData.landing_uair,0x1)
Character.edit_action_parameters(OPTIMUS,Action.AttackAirD,File.OPTIMUS_ANIM_DAIR,OptimusCombatData.dair,0x1)
Character.edit_action_parameters(OPTIMUS,Action.LandingAirD,File.OPTIMUS_ANIM_LANDING_DAIR,OptimusCombatData.landing_dair,0x1)
