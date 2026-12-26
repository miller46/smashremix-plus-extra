scope MisesSounds {
}
// Original suited figure on the native compatibility foundation.
include "./falcon_runtime.asm"
include "./moves_data.asm"
include "./MisesSpecial.asm"
Character.edit_action_parameters(MISES, Action.Idle, File.MISES_ANIM_IDLE, -1, 0x1)
// First original fictional move group; no historical fighting/voice claim.
Character.edit_action_parameters(MISES, 0xE4, File.MISES_ANIM_NSP_GROUND, MisesMovesData.NSP_moveset, 0x1)
Character.edit_action_parameters(MISES, 0xE5, File.MISES_ANIM_NSP_AIR, MisesMovesData.NSP_moveset, 0x1)
Character.edit_action(MISES, 0xE4, 0x12, MisesSpecial.nsp_main_, 0, MisesSpecial.physics_, MisesSpecial.nsp_collision_)
Character.edit_action(MISES, 0xE5, 0x12, MisesSpecial.nsp_main_, 0, MisesSpecial.physics_, MisesSpecial.nsp_collision_)
Character.table_patch_start(ground_nsp, Character.id.MISES, 0x4)
dw MisesSpecial.initial_nsp_ground_
OS.patch_end()
Character.table_patch_start(air_nsp, Character.id.MISES, 0x4)
dw MisesSpecial.initial_nsp_air_
OS.patch_end()
Character.edit_action_parameters(MISES, 0xEB, File.MISES_ANIM_USP_GROUND, MisesMovesData.USP_moveset, 0x1)
Character.edit_action_parameters(MISES, 0xEE, File.MISES_ANIM_USP_AIR, MisesMovesData.USP_moveset, 0x1)
Character.edit_action(MISES, 0xEB, -1, MisesSpecial.usp_main_, 0, MisesSpecial.physics_, MisesSpecial.usp_collision_)
Character.edit_action(MISES, 0xEE, -1, MisesSpecial.usp_main_, 0, MisesSpecial.physics_, MisesSpecial.usp_collision_)
Character.table_patch_start(ground_usp, Character.id.MISES, 0x4)
dw MisesSpecial.initial_usp_ground_
OS.patch_end()
Character.table_patch_start(air_usp, Character.id.MISES, 0x4)
dw MisesSpecial.initial_usp_air_
OS.patch_end()
Character.edit_action_parameters(MISES, Action.FallSpecial, File.MISES_ANIM_FALL_SPECIAL, MisesMovesData.empty_moveset, 0x1)
Character.edit_action_parameters(MISES, Action.LandingSpecial, File.MISES_ANIM_LANDING_SPECIAL, MisesMovesData.empty_moveset, 0x1)
Character.edit_menu_action_parameters(MISES,0,File.MISES_ANIM_MENU_WAIT,MisesMovesData.empty_moveset,0x1)
Character.edit_menu_action_parameters(MISES,4,File.MISES_ANIM_MENU_SELECTED,MisesMovesData.empty_moveset,0x1)
Character.edit_action_parameters(MISES,0x1C,File.MISES_ANIM_CROUCH,-1,0x1)
Character.edit_action_parameters(MISES,0x1D,File.MISES_ANIM_CROUCH_IDLE,-1,0x1)
Character.edit_action_parameters(MISES,0x1E,File.MISES_ANIM_CROUCH_END,-1,0x1)
Character.edit_action_parameters(MISES,0xE6,File.MISES_ANIM_DSP_GROUND,MisesMovesData.dsp_ground,0x1)
Character.edit_action_parameters(MISES,0xE7,File.MISES_ANIM_DSP_AIR,MisesMovesData.dsp_air,0x1)
Character.edit_action(MISES,0xE6,0x12,MisesSpecial.nsp_main_,0,MisesSpecial.physics_,MisesSpecial.nsp_collision_)
Character.edit_action(MISES,0xE7,0x12,MisesSpecial.nsp_main_,0,MisesSpecial.physics_,MisesSpecial.nsp_collision_)
Character.table_patch_start(ground_dsp,Character.id.MISES,4)
dw MisesSpecial.initial_dsp_ground_
OS.patch_end()
Character.table_patch_start(air_dsp,Character.id.MISES,4)
dw MisesSpecial.initial_dsp_air_
OS.patch_end()
Character.edit_action_parameters(MISES,0xB,File.MISES_ANIM_WALK_SLOW,-1,0x1)
Character.edit_action_parameters(MISES,0xC,File.MISES_ANIM_WALK_MEDIUM,-1,0x1)
Character.edit_action_parameters(MISES,0xD,File.MISES_ANIM_WALK_FAST,-1,0x1)
Character.edit_action_parameters(MISES,0xF,File.MISES_ANIM_DASH,-1,0x1)
Character.edit_action_parameters(MISES,0x10,File.MISES_ANIM_RUN,-1,0x1)
Character.edit_action_parameters(MISES,0x11,File.MISES_ANIM_RUN_BRAKE,-1,0x1)
Character.edit_action_parameters(MISES,0x12,File.MISES_ANIM_TURN,-1,0x1)
// Original Mises air/turn body acting; native inputs, events and callbacks stay unchanged.
// command=-1 retains EACH native event offset, including both shared jump-squat routes.
// Mixed hidden-root trees are measured [1or2,4..28]; original programs are copied RAW.
Character.edit_action_parameters(MISES,0x13,File.MISES_ANIM_RUN_TURN,-1,0x40000001)
Character.edit_action_parameters(MISES,0x14,File.MISES_ANIM_JUMP_SQUAT,-1,0x00000001)
Character.edit_action_parameters(MISES,0x15,File.MISES_ANIM_JUMP_SQUAT,-1,0x00000001)
Character.edit_action_parameters(MISES,0x16,File.MISES_ANIM_JUMP_F,-1,0x00000001)
Character.edit_action_parameters(MISES,0x17,File.MISES_ANIM_JUMP_B,-1,0x80000001)
Character.edit_action_parameters(MISES,0x18,File.MISES_ANIM_AIR_JUMP_F,-1,0x00000001)
Character.edit_action_parameters(MISES,0x19,File.MISES_ANIM_AIR_JUMP_B,-1,0x80000001)
Character.edit_action_parameters(MISES,0x1A,File.MISES_ANIM_FALL,-1,0x00000001)
Character.edit_action_parameters(MISES,0x1B,File.MISES_ANIM_FALL_AERIAL,-1,0x00000001)
Character.edit_action_parameters(MISES,0x1F,File.MISES_ANIM_LANDING_LIGHT,-1,0x00000001)
Character.edit_action_parameters(MISES,0x20,File.MISES_ANIM_LANDING_HEAVY,-1,0x00000001)

include "./seminar.asm"
scope Mises {
include "./MisesGrabs.asm"
}
// Original quiet90+30 arrival; native lifecycle/physics/map retained.
// flags40000001 select16-bit TransN AND body scripts, all roots neutral.
// No donor car, new teleport effect, sound, persistent cache or callback.
scope MisesEntrance {
    scope begin_: {
        lw t0, 0x0084(s1)
        bne t0, s0, _continue
        nop
        lw t0, 0x0004(s0)
        bne t0, s1, _continue
        nop
        lw t0, 0x0008(s0)
        ori t1, r0, Character.id.MISES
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
    Moveset.END()
    end_moves:
    Moveset.END()
}
Character.edit_action_parameters(MISES,0xE0,File.MISES_ANIM_ENTRY_START,MisesEntrance.start_moves,0x40000001)
Character.edit_action_parameters(MISES,0xE1,File.MISES_ANIM_ENTRY_START,MisesEntrance.start_moves,0x40000001)
Character.edit_action_parameters(MISES,0xE2,File.MISES_ANIM_ENTRY_END,MisesEntrance.end_moves,0x40000001)
Character.edit_action_parameters(MISES,0xE3,File.MISES_ANIM_ENTRY_END,MisesEntrance.end_moves,0x40000001)
Character.table_patch_start(entry_script,Character.id.MISES,0x4)
dw MisesEntrance.begin_
OS.patch_end()

Character.edit_menu_action_parameters(MISES,1,File.MISES_ANIM_MENU_VICTORY_1,MisesMovesData.empty_moveset,0x1)
Character.edit_menu_action_parameters(MISES,2,File.MISES_ANIM_MENU_VICTORY_2,MisesMovesData.empty_moveset,0x1)
Character.edit_menu_action_parameters(MISES,3,File.MISES_ANIM_MENU_VICTORY_3,MisesMovesData.empty_moveset,0x1)
Character.edit_menu_action_parameters(MISES,5,File.MISES_ANIM_MENU_LOSE,MisesMovesData.empty_moveset,0x1)
include "./suits.asm"
Character.set_default_costumes(Character.id.MISES, 0, 1, 2, 3, 1, 0, 2)
Teams.add_team_costume(YELLOW, MISES, 3)
Character.set_costume_shield_colors(MISES, BLUE, RED, GREEN, WHITE, BLUE, RED, GREEN, WHITE)
