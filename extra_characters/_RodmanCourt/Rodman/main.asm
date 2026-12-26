scope RodmanSounds {
}
// Original athlete / authentic Hangtime head with owned chest-pass and dunk.
include "./falcon_runtime.asm"
include "./moves_data.asm"
include "./RodmanBasketball.asm"
Character.edit_action_parameters(RODMAN, Action.Idle, File.RODMAN_ANIM_IDLE, -1, 0x1)
Character.edit_action_parameters(RODMAN, 0xE4, File.RODMAN_ANIM_PASS_GROUND, RodmanBasketball.empty_moveset, 0x1)
Character.edit_action_parameters(RODMAN, 0xE5, File.RODMAN_ANIM_PASS_AIR, RodmanBasketball.empty_moveset, 0x1)
Character.edit_action_parameters(RODMAN, 0xEB, File.RODMAN_ANIM_DUNK_GROUND, RodmanBasketball.empty_moveset, 0x1)
Character.edit_action_parameters(RODMAN, 0xEE, File.RODMAN_ANIM_DUNK_AIR, RodmanBasketball.empty_moveset, 0x1)
Character.edit_action_parameters(RODMAN, 0x3A, File.RODMAN_ANIM_FALL_SPECIAL, -1, 0x1)
Character.edit_action_parameters(RODMAN, 0x3B, File.RODMAN_ANIM_LANDING_SPECIAL, -1, 0x1)
Character.edit_action(RODMAN, 0xE4, 0x12, RodmanBasketball.pass_main_, 0, RodmanBasketball.physics_, RodmanBasketball.pass_collision_)
Character.edit_action(RODMAN, 0xE5, 0x12, RodmanBasketball.pass_main_, 0, RodmanBasketball.physics_, RodmanBasketball.pass_collision_)
Character.edit_action(RODMAN, 0xEB, 0x12, RodmanBasketball.dunk_main_, 0, RodmanBasketball.physics_, RodmanBasketball.dunk_collision_)
Character.edit_action(RODMAN, 0xEE, 0x12, RodmanBasketball.dunk_main_, 0, RodmanBasketball.physics_, RodmanBasketball.dunk_collision_)
Character.table_patch_start(ground_nsp, Character.id.RODMAN, 4)
dw RodmanBasketball.pass_ground_
OS.patch_end()
Character.table_patch_start(air_nsp, Character.id.RODMAN, 4)
dw RodmanBasketball.pass_air_
OS.patch_end()
Character.table_patch_start(ground_usp, Character.id.RODMAN, 4)
dw RodmanBasketball.dunk_ground_
OS.patch_end()
Character.table_patch_start(air_usp, Character.id.RODMAN, 4)
dw RodmanBasketball.dunk_air_
OS.patch_end()
Character.table_patch_start(initial_script, Character.id.RODMAN, 4)
dw RodmanBasketball.initial_script_
OS.patch_end()
Character.table_patch_start(crowd_chant_fgm, Character.id.RODMAN, 0x2)
dh 0x02B7
OS.patch_end()

// Down B uses the existing BOXOUT slots for the two-hand slam and dive.
// Existing pass/dunk, movement input and original runtime bytes remain separate.
include "./kit_data.asm"
include "./RodmanKit.asm"
Character.edit_action_parameters(RODMAN,0xBE,File.RODMAN_ANIM_JAB_1,RodmanKitData.jab_1,0x1)
Character.edit_action_parameters(RODMAN,0xBF,File.RODMAN_ANIM_JAB_2,RodmanKitData.jab_2,0x1)
Character.edit_action_parameters(RODMAN,0xDC,File.RODMAN_ANIM_JAB_3,RodmanKitData.jab_3,0x1)
Character.edit_action_parameters(RODMAN,0xE6,File.RODMAN_ANIM_BOXOUT_GROUND,RodmanKitData.boxout_ground,0x1)
Character.edit_action_parameters(RODMAN,0xE9,File.RODMAN_ANIM_BOXOUT_AIR,RodmanKitData.boxout_air,0x1)
Character.edit_action(RODMAN,0xDC,0x12,RodmanKit.main_,0,0x800D8BB4,0x800DDF44)
Character.edit_action(RODMAN,0xE6,0x12,RodmanKit.main_,0,RodmanKit.box_physics_,RodmanKit.box_collision_)
Character.edit_action(RODMAN,0xE9,0x12,RodmanKit.main_,0,RodmanKit.box_physics_,RodmanKit.box_collision_)
Character.edit_action_parameters(RODMAN,0xDD,File.RODMAN_ANIM_JAB_3,RodmanKitData.inactive,0x1)
Character.edit_action(RODMAN,0xDD,0x12,RodmanKit.inactive_main_,0,0x800D8BB4,0x800DDF44)
Character.edit_action_parameters(RODMAN,0xDE,File.RODMAN_ANIM_JAB_3,RodmanKitData.inactive,0x1)
Character.edit_action(RODMAN,0xDE,0x12,RodmanKit.inactive_main_,0,0x800D8BB4,0x800DDF44)
Character.edit_action_parameters(RODMAN,0xDF,File.RODMAN_ANIM_JAB_3,RodmanKitData.inactive,0x1)
Character.edit_action(RODMAN,0xDF,0x12,RodmanKit.inactive_main_,0,0x800D8BB4,0x800DDF44)
Character.edit_action_parameters(RODMAN,0xE7,File.RODMAN_ANIM_BOXOUT_AIR,RodmanKitData.inactive,0x1)
Character.edit_action(RODMAN,0xE7,0x12,RodmanKit.inactive_main_,0,0x800D8BB4,0x800DDF44)
Character.edit_action_parameters(RODMAN,0xE8,File.RODMAN_ANIM_BOXOUT_AIR,RodmanKitData.inactive,0x1)
Character.edit_action(RODMAN,0xE8,0x12,RodmanKit.inactive_main_,0,0x800D8BB4,0x800DDF44)
Character.edit_action_parameters(RODMAN,0xEA,File.RODMAN_ANIM_BOXOUT_AIR,RodmanKitData.inactive,0x1)
Character.edit_action(RODMAN,0xEA,0x12,RodmanKit.inactive_main_,0,0x800D8BB4,0x800DDF44)
Character.table_patch_start(jab_3,Character.id.RODMAN,4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab,Character.id.RODMAN,4)
dw Character.rapid_jab.DISABLED
OS.patch_end()
Character.table_patch_start(on_action_changed,Character.id.RODMAN,4)
dw Rodman.route_
OS.patch_end()
Character.table_patch_start(ground_dsp,Character.id.RODMAN,4)
dw RodmanKit.box_ground_
OS.patch_end()
Character.table_patch_start(air_dsp,Character.id.RODMAN,4)
dw RodmanKit.box_air_
OS.patch_end()
Character.table_patch_start(initial_script,Character.id.RODMAN,4)
dw RodmanKit.initial_script_
OS.patch_end()

// Phase 1: keep native movement, contact and turn callbacks.
Character.edit_action_parameters(RODMAN,Action.Walk1,File.RODMAN_ANIM_WALK_SLOW,-1,0x1)
Character.edit_action_parameters(RODMAN,Action.Walk2,File.RODMAN_ANIM_WALK_MEDIUM,-1,0x1)
Character.edit_action_parameters(RODMAN,Action.Walk3,File.RODMAN_ANIM_WALK_FAST,-1,0x1)
Character.edit_action_parameters(RODMAN,Action.Turn,File.RODMAN_ANIM_TURN,-1,0x1)
Character.edit_action_parameters(RODMAN,Action.Crouch,File.RODMAN_ANIM_CROUCH,-1,0x1)
Character.edit_action_parameters(RODMAN,Action.CrouchIdle,File.RODMAN_ANIM_CROUCH_IDLE,-1,0x1)
Character.edit_action_parameters(RODMAN,Action.CrouchEnd,File.RODMAN_ANIM_CROUCH_END,-1,0x1)
Character.edit_menu_action_parameters(RODMAN,0,File.RODMAN_ANIM_MENU_WAIT,RodmanBasketball.empty_moveset,0x1)
Character.edit_menu_action_parameters(RODMAN,4,File.RODMAN_ANIM_MENU_SELECTED,RodmanBasketball.empty_moveset,0x1)

// Court movement, preserving native events.
Character.edit_action_parameters(RODMAN,0xF,File.RODMAN_ANIM_DASH,-1,0x1)
Character.edit_action_parameters(RODMAN,0x10,File.RODMAN_ANIM_RUN,-1,0x1)
Character.edit_action_parameters(RODMAN,0x11,File.RODMAN_ANIM_RUN_BRAKE,-1,0x1)
Character.edit_action_parameters(RODMAN,0x13,File.RODMAN_ANIM_RUN_TURN,-1,0x40000001)
Character.edit_action_parameters(RODMAN,0x14,File.RODMAN_ANIM_JUMP_SQUAT,-1,0x00000001)
Character.edit_action_parameters(RODMAN,0x15,File.RODMAN_ANIM_JUMP_SQUAT,-1,0x00000001)
Character.edit_action_parameters(RODMAN,0x16,File.RODMAN_ANIM_JUMP_F,-1,0x00000001)
Character.edit_action_parameters(RODMAN,0x17,File.RODMAN_ANIM_JUMP_B,-1,0x80000001)
Character.edit_action_parameters(RODMAN,0x18,File.RODMAN_ANIM_AIR_JUMP_F,-1,0x00000001)
Character.edit_action_parameters(RODMAN,0x19,File.RODMAN_ANIM_AIR_JUMP_B,-1,0x1)
Character.edit_action_parameters(RODMAN,0x1A,File.RODMAN_ANIM_FALL,-1,0x00000001)
Character.edit_action_parameters(RODMAN,0x1B,File.RODMAN_ANIM_FALL_AERIAL,-1,0x00000001)
Character.edit_action_parameters(RODMAN,0x1F,File.RODMAN_ANIM_LANDING_LIGHT,-1,0x00000001)
Character.edit_action_parameters(RODMAN,0x20,File.RODMAN_ANIM_LANDING_HEAVY,-1,0x00000001)

scope Rodman {
    scope route_: {
        addiu t0,a1,-0xA6
        sltiu t0,t0,5
        beqz t0,_special
        nop
        j RodmanGrabs.on_action_changed_
        nop
        _special:
        j RodmanKit.on_action_changed_
        nop
    }
    include "./attacks_data.asm"
Character.edit_action_parameters(RODMAN,Action.FTiltHigh,File.RODMAN_ANIM_FTILT_HIGH,RodmanAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(RODMAN,Action.FTiltMidHigh,File.RODMAN_ANIM_FTILT_HIGH,RodmanAttacksData.ftilt_high,0x1)
Character.edit_action_parameters(RODMAN,Action.FTilt,File.RODMAN_ANIM_FTILT,RodmanAttacksData.ftilt,0x1)
Character.edit_action_parameters(RODMAN,Action.FTiltMidLow,File.RODMAN_ANIM_FTILT_LOW,RodmanAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(RODMAN,Action.FTiltLow,File.RODMAN_ANIM_FTILT_LOW,RodmanAttacksData.ftilt_low,0x1)
Character.edit_action_parameters(RODMAN,Action.UTilt,File.RODMAN_ANIM_UTILT,RodmanAttacksData.utilt,0x1)
Character.edit_action_parameters(RODMAN,Action.DTilt,File.RODMAN_ANIM_DTILT,RodmanAttacksData.dtilt,0x1)
// Existing native optional charge, common air physics/landing and finite own poses.
include "./combat_data.asm"
scope RodmanCombat {
    OS.align(4)
    charge_frames:
    db 10,8,8,0
    ChargeSmashAttacks.set_charged_smash_attacks(Character.id.RODMAN,charge_frames)
}
Character.edit_action_parameters(RODMAN,Action.FSmashHigh,File.RODMAN_ANIM_FSMASH,RodmanCombatData.fsmash,0x1)
Character.edit_action_parameters(RODMAN,Action.FSmashMidHigh,File.RODMAN_ANIM_FSMASH,RodmanCombatData.fsmash,0x1)
Character.edit_action_parameters(RODMAN,Action.FSmash,File.RODMAN_ANIM_FSMASH,RodmanCombatData.fsmash,0x1)
Character.edit_action_parameters(RODMAN,Action.FSmashMidLow,File.RODMAN_ANIM_FSMASH,RodmanCombatData.fsmash,0x1)
Character.edit_action_parameters(RODMAN,Action.FSmashLow,File.RODMAN_ANIM_FSMASH,RodmanCombatData.fsmash,0x1)
Character.edit_action_parameters(RODMAN,Action.USmash,File.RODMAN_ANIM_USMASH,RodmanCombatData.usmash,0x1)
Character.edit_action_parameters(RODMAN,Action.DSmash,File.RODMAN_ANIM_DSMASH,RodmanCombatData.dsmash,0x1)
Character.edit_action_parameters(RODMAN,Action.AttackAirN,File.RODMAN_ANIM_NAIR,RodmanCombatData.nair,0x1)
Character.edit_action_parameters(RODMAN,Action.LandingAirN,File.RODMAN_ANIM_LANDING_NAIR,RodmanCombatData.landing_nair,0x1)
Character.edit_action_parameters(RODMAN,Action.AttackAirF,File.RODMAN_ANIM_FAIR,RodmanCombatData.fair,0x1)
Character.edit_action_parameters(RODMAN,Action.LandingAirF,File.RODMAN_ANIM_LANDING_FAIR,RodmanCombatData.landing_fair,0x1)
Character.edit_action_parameters(RODMAN,Action.AttackAirB,File.RODMAN_ANIM_BAIR,RodmanCombatData.bair,0x1)
Character.edit_action_parameters(RODMAN,Action.LandingAirB,File.RODMAN_ANIM_LANDING_BAIR,RodmanCombatData.landing_bair,0x1)
Character.edit_action_parameters(RODMAN,Action.AttackAirU,File.RODMAN_ANIM_UAIR,RodmanCombatData.uair,0x1)
Character.edit_action_parameters(RODMAN,Action.LandingAirU,File.RODMAN_ANIM_LANDING_UAIR,RodmanCombatData.landing_uair,0x1)
Character.edit_action_parameters(RODMAN,Action.AttackAirD,File.RODMAN_ANIM_DAIR,RodmanCombatData.dair,0x1)
Character.edit_action_parameters(RODMAN,Action.LandingAirD,File.RODMAN_ANIM_LANDING_DAIR,RodmanCombatData.landing_dair,0x1)

// Keep native C0 update/interrupt/physics/map; add owned mixed TransN tree.
include "./dash_data.asm"
Character.edit_action_parameters(RODMAN,0xC0,File.RODMAN_ANIM_DASH_ATTACK,RodmanDashData.dash_attack,0x40000001)

include "./RodmanGrabs.asm"
// Fourth native hidden flag explicitly enables existing root29, parent4.
// GrabWait has no descriptor and holds the exact terminal Pull pose.
Character.edit_action_parameters(RODMAN,Action.Grab,File.RODMAN_ANIM_GRAB,RodmanGrabsData.grab,0x10000001)
Character.edit_action_parameters(RODMAN,Action.GrabPull,File.RODMAN_ANIM_GRAB_PULL,RodmanGrabsData.grab_pull,0x10000001)
Character.edit_action_parameters(RODMAN,Action.ThrowF,File.RODMAN_ANIM_THROW_F,RodmanGrabsData.throw_f,0x10000001)
Character.edit_action_parameters(RODMAN,Action.ThrowB,File.RODMAN_ANIM_THROW_B,RodmanGrabsData.throw_b,0x10000001)
}
include "./hair.asm"
Character.edit_action_parameters(RODMAN,0x23,File.RODMAN_ANIM_TEETER,-1,0x1)
Character.edit_action_parameters(RODMAN,0x24,File.RODMAN_ANIM_TEETER_START,-1,0x1)
Character.edit_action_parameters(RODMAN,0x25,File.RODMAN_ANIM_HURT_HIGH_1,-1,0x1)
Character.edit_action_parameters(RODMAN,0x26,File.RODMAN_ANIM_HURT_HIGH_2,-1,0x1)
Character.edit_action_parameters(RODMAN,0x27,File.RODMAN_ANIM_HURT_HIGH_3,-1,0x1)
Character.edit_action_parameters(RODMAN,0x28,File.RODMAN_ANIM_HURT_MID_1,-1,0x1)
Character.edit_action_parameters(RODMAN,0x29,File.RODMAN_ANIM_HURT_MID_2,-1,0x1)
Character.edit_action_parameters(RODMAN,0x2a,File.RODMAN_ANIM_HURT_MID_3,-1,0x1)
Character.edit_action_parameters(RODMAN,0x2b,File.RODMAN_ANIM_HURT_LOW_1,-1,0x1)
Character.edit_action_parameters(RODMAN,0x2c,File.RODMAN_ANIM_HURT_LOW_2,-1,0x1)
Character.edit_action_parameters(RODMAN,0x2d,File.RODMAN_ANIM_HURT_LOW_3,-1,0x1)
Character.edit_action_parameters(RODMAN,0x2e,File.RODMAN_ANIM_HURT_AIR_1,-1,0x1)
Character.edit_action_parameters(RODMAN,0x2f,File.RODMAN_ANIM_HURT_AIR_2,-1,0x1)
Character.edit_action_parameters(RODMAN,0x30,File.RODMAN_ANIM_HURT_AIR_3,-1,0x1)
Character.edit_action_parameters(RODMAN,0x54,File.RODMAN_ANIM_CLIFF_CATCH,-1,0x40000001)
Character.edit_action_parameters(RODMAN,0x55,File.RODMAN_ANIM_CLIFF_WAIT,-1,0x40000001)
Character.edit_menu_action_parameters(RODMAN,1,File.RODMAN_ANIM_MENU_VICTORY_1,RodmanBasketball.empty_moveset,0x1)
Character.edit_menu_action_parameters(RODMAN,2,File.RODMAN_ANIM_MENU_VICTORY_2,RodmanBasketball.empty_moveset,0x1)
Character.edit_menu_action_parameters(RODMAN,3,File.RODMAN_ANIM_MENU_VICTORY_3,RodmanBasketball.empty_moveset,0x1)
Character.edit_menu_action_parameters(RODMAN,5,File.RODMAN_ANIM_MENU_LOSE,RodmanBasketball.empty_moveset,0x1)
scope RodmanEntrance {
    scope begin_: {
        lw t0, 0x0084(s1)
        bne t0, s0, _continue
        nop
        lw t0, 0x0004(s0)
        bne t0, s1, _continue
        nop
        lw t0, 0x0008(s0)
        ori t1, r0, Character.id.RODMAN
        bne t0, t1, _continue
        nop
        lw t0, 0x0B1C(s0)
        ori t1, r0, 1
        beq t0, t1, _own
        addiu t2, r0, -1
        bne t0, t2, _continue
        nop
    _own:
        sw t0, 0x0044(s0)
        sw r0, 0x0B24(s0)
    _continue:
        j 0x8013DD68
        nop
    }
    OS.align(4)
    start_moves:
    Moveset.AFTER(1)
    Moveset.SET_FLAG(2)
    Moveset.AFTER(18)
    Moveset.SFX(RodmanSounds.FGM.SQUEAK)
    Moveset.END()
    end_moves:
    Moveset.END()
}
Character.edit_action_parameters(RODMAN,0xE0,File.RODMAN_ANIM_ENTRY_START,RodmanEntrance.start_moves,0x40000001)
Character.edit_action_parameters(RODMAN,0xE1,File.RODMAN_ANIM_ENTRY_START,RodmanEntrance.start_moves,0x40000001)
Character.edit_action_parameters(RODMAN,0xE2,File.RODMAN_ANIM_ENTRY_END,RodmanEntrance.end_moves,0x40000001)
Character.edit_action_parameters(RODMAN,0xE3,File.RODMAN_ANIM_ENTRY_END,RodmanEntrance.end_moves,0x40000001)
Character.table_patch_start(entry_script,Character.id.RODMAN,0x4)
dw RodmanEntrance.begin_
OS.patch_end()

scope RodmanTaunt {
    OS.align(4)
    taunt:
    Moveset.SLOPE_CONTOUR(3)
    Moveset.AFTER(6)
    Moveset.SFX(RodmanSounds.FGM.SQUEAK)
    Moveset.AFTER(60)
    Moveset.SET_FLAG(1)
    Moveset.END()
}
Character.edit_action_parameters(RODMAN,0xBD,File.RODMAN_ANIM_TAUNT,RodmanTaunt.taunt,0x1)
