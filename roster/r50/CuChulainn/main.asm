// Local sound bank for Cú. Keep existing gameplay labels at file scope.
scope CuChulainn {
}
// Ulster thrust, two-horse charge and rising spear.
include "./falcon_runtime.asm"
include "./moves_data.asm"
include "./CuSpecials.asm"
include "./CuThrust.asm"
include "./CuRiastrad.asm"
include "./CuVehicle.asm"
Character.edit_action_parameters(CUCHULAINN, Action.Idle, File.CUCHULAINN_ANIM_IDLE, -1, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xE4, File.CUCHULAINN_ANIM_THRUST_WIND_GROUND, CuMovesData.thrust_wind_moveset, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xE5, File.CUCHULAINN_ANIM_THRUST_WIND_AIR, CuMovesData.thrust_wind_moveset, 0x1)
Character.edit_action(CUCHULAINN, 0xE4, 0x12, CuThrust.main_, 0, CuThrust.physics_, CuThrust.collision_)
Character.edit_action(CUCHULAINN, 0xE5, 0x12, CuThrust.main_, 0, CuThrust.physics_, CuThrust.collision_)
Character.edit_action_parameters(CUCHULAINN, 0xE6, File.CUCHULAINN_ANIM_MOUNT_START, CuMovesData.empty_moveset, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xE7, File.CUCHULAINN_ANIM_MOUNT_AIR_WHIFF, CuMovesData.empty_moveset, 0x1)
Character.edit_action(CUCHULAINN, 0xE6, 0x12, CuSpecials.mount_main_, 0, CuSpecials.mount_physics_, CuSpecials.mount_collision_)
Character.edit_action(CUCHULAINN, 0xE7, 0x12, CuSpecials.mount_main_, 0, CuSpecials.mount_physics_, CuSpecials.mount_collision_)
Character.add_new_action_params(CUCHULAINN, CUCHULAINN_MOUNT_RUN, -1, File.CUCHULAINN_ANIM_MOUNT_RUN, CuMovesData.charge_moveset, 0x1)
Character.add_new_action(CUCHULAINN, CUCHULAINN_MOUNT_RUN, -1, ActionParams.CUCHULAINN_MOUNT_RUN, 0x12, CuSpecials.mount_main_, 0, CuSpecials.mount_physics_, CuSpecials.mount_collision_)
Character.add_new_action_params(CUCHULAINN, CUCHULAINN_MOUNT_END, -1, File.CUCHULAINN_ANIM_MOUNT_END, CuMovesData.empty_moveset, 0x1)
Character.add_new_action(CUCHULAINN, CUCHULAINN_MOUNT_END, -1, ActionParams.CUCHULAINN_MOUNT_END, 0x12, CuSpecials.mount_main_, 0, CuSpecials.physics_, CuSpecials.mount_collision_)
Character.add_new_action_params(CUCHULAINN, CUCHULAINN_MOUNT_END_AIR, -1, File.CUCHULAINN_ANIM_MOUNT_END_AIR, CuMovesData.empty_moveset, 0x1)
Character.add_new_action(CUCHULAINN, CUCHULAINN_MOUNT_END_AIR, -1, ActionParams.CUCHULAINN_MOUNT_END_AIR, 0x12, CuSpecials.mount_main_, 0, CuSpecials.physics_, CuSpecials.mount_collision_)
Character.edit_action_parameters(CUCHULAINN, 0xEB, File.CUCHULAINN_ANIM_ASCENT_GROUND, CuMovesData.ascent_moveset, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xEE, File.CUCHULAINN_ANIM_ASCENT_AIR, CuMovesData.ascent_moveset, 0x1)
Character.edit_action(CUCHULAINN, 0xEB, 0x13, CuSpecials.ascent_main_, 0, CuSpecials.ascent_physics_, CuSpecials.ascent_collision_)
Character.edit_action(CUCHULAINN, 0xEE, 0x13, CuSpecials.ascent_main_, 0, CuSpecials.ascent_physics_, CuSpecials.ascent_collision_)
Character.edit_action_parameters(CUCHULAINN, Action.Fall, File.CUCHULAINN_ANIM_FALL, -1, 0x1)
Character.edit_action_parameters(CUCHULAINN, Action.FallAerial, File.CUCHULAINN_ANIM_FALL, -1, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0x3A, File.CUCHULAINN_ANIM_FALL_SPECIAL, -1, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0x3B, File.CUCHULAINN_ANIM_LANDING_SPECIAL, -1, 0x1)
Character.add_new_action_params(CUCHULAINN, CUCHULAINN_THRUST_HOLD_GROUND, -1, File.CUCHULAINN_ANIM_THRUST_HOLD_GROUND, CuMovesData.thrust_hold_moveset, 0x1)
Character.add_new_action(CUCHULAINN, CUCHULAINN_THRUST_HOLD_GROUND, -1, ActionParams.CUCHULAINN_THRUST_HOLD_GROUND, 0x12, CuThrust.main_, 0, CuThrust.physics_, CuThrust.collision_)
Character.add_new_action_params(CUCHULAINN, CUCHULAINN_THRUST_HOLD_AIR, -1, File.CUCHULAINN_ANIM_THRUST_HOLD_AIR, CuMovesData.thrust_hold_moveset, 0x1)
Character.add_new_action(CUCHULAINN, CUCHULAINN_THRUST_HOLD_AIR, -1, ActionParams.CUCHULAINN_THRUST_HOLD_AIR, 0x12, CuThrust.main_, 0, CuThrust.physics_, CuThrust.collision_)
Character.add_new_action_params(CUCHULAINN, CUCHULAINN_THRUST_TAP_GROUND, -1, File.CUCHULAINN_ANIM_THRUST_TAP_GROUND, CuMovesData.thrust_tap_moveset, 0x1)
Character.add_new_action(CUCHULAINN, CUCHULAINN_THRUST_TAP_GROUND, -1, ActionParams.CUCHULAINN_THRUST_TAP_GROUND, 0x12, CuThrust.main_, 0, CuThrust.physics_, CuThrust.collision_)
Character.add_new_action_params(CUCHULAINN, CUCHULAINN_THRUST_TAP_AIR, -1, File.CUCHULAINN_ANIM_THRUST_TAP_AIR, CuMovesData.thrust_tap_moveset, 0x1)
Character.add_new_action(CUCHULAINN, CUCHULAINN_THRUST_TAP_AIR, -1, ActionParams.CUCHULAINN_THRUST_TAP_AIR, 0x12, CuThrust.main_, 0, CuThrust.physics_, CuThrust.collision_)
Character.add_new_action_params(CUCHULAINN, CUCHULAINN_THRUST_FULL_GROUND, -1, File.CUCHULAINN_ANIM_THRUST_FULL_GROUND, CuMovesData.thrust_full_moveset, 0x1)
Character.add_new_action(CUCHULAINN, CUCHULAINN_THRUST_FULL_GROUND, -1, ActionParams.CUCHULAINN_THRUST_FULL_GROUND, 0x12, CuThrust.main_, 0, CuThrust.physics_, CuThrust.collision_)
Character.add_new_action_params(CUCHULAINN, CUCHULAINN_THRUST_FULL_AIR, -1, File.CUCHULAINN_ANIM_THRUST_FULL_AIR, CuMovesData.thrust_full_moveset, 0x1)
Character.add_new_action(CUCHULAINN, CUCHULAINN_THRUST_FULL_AIR, -1, ActionParams.CUCHULAINN_THRUST_FULL_AIR, 0x12, CuThrust.main_, 0, CuThrust.physics_, CuThrust.collision_)
Character.table_patch_start(ground_nsp, Character.id.CUCHULAINN, 4)
dw CuThrust.ground_
OS.patch_end()
Character.table_patch_start(air_nsp, Character.id.CUCHULAINN, 4)
dw CuThrust.air_
OS.patch_end()
Character.table_patch_start(ground_dsp, Character.id.CUCHULAINN, 4)
dw CuSpecials.mount_ground_
OS.patch_end()
Character.table_patch_start(air_dsp, Character.id.CUCHULAINN, 4)
dw CuSpecials.mount_air_
OS.patch_end()
Character.table_patch_start(ground_usp, Character.id.CUCHULAINN, 4)
dw CuSpecials.ascent_ground_
OS.patch_end()
Character.table_patch_start(air_usp, Character.id.CUCHULAINN, 4)
dw CuSpecials.ascent_air_
OS.patch_end()
Character.table_patch_start(initial_script, Character.id.CUCHULAINN, 4)
dw CuSpecials.initial_script_
OS.patch_end()

include "./guard_data.asm"
Character.edit_action_parameters(CUCHULAINN, 0xDD, File.CUCHULAINN_ANIM_RAPID_START, CuGuardData.rapid_start, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xDE, File.CUCHULAINN_ANIM_RAPID_LOOP, CuGuardData.rapid_loop, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xDF, File.CUCHULAINN_ANIM_RAPID_END, CuGuardData.rapid_end, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xBE, File.CUCHULAINN_ANIM_JAB_1, CuGuardData.jab_1, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xBF, File.CUCHULAINN_ANIM_JAB_2, CuGuardData.jab_2, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xC1, File.CUCHULAINN_ANIM_CHECK_HIGH, CuGuardData.check_high, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xC2, File.CUCHULAINN_ANIM_CHECK_HIGH, CuGuardData.check_high, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xC3, File.CUCHULAINN_ANIM_CHECK_MID, CuGuardData.check_mid, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xC4, File.CUCHULAINN_ANIM_CHECK_LOW, CuGuardData.check_low, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xC5, File.CUCHULAINN_ANIM_CHECK_LOW, CuGuardData.check_low, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xCA, File.CUCHULAINN_ANIM_BASH_HIGH, CuGuardData.bash_high, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xCB, File.CUCHULAINN_ANIM_BASH_HIGH, CuGuardData.bash_high, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xCC, File.CUCHULAINN_ANIM_BASH_MID, CuGuardData.bash_mid, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xCD, File.CUCHULAINN_ANIM_BASH_LOW, CuGuardData.bash_low, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xCE, File.CUCHULAINN_ANIM_BASH_LOW, CuGuardData.bash_low, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xCF, File.CUCHULAINN_ANIM_SKY_CUT, CuGuardData.sky_cut, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xD0, File.CUCHULAINN_ANIM_REAP, CuGuardData.reap, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xC7, File.CUCHULAINN_ANIM_SPEAR_UP_TILT, CuGuardData.spear_up_tilt, 0x1)
include "./CuFlurry.asm"
Character.table_patch_start(jab_3, Character.id.CUCHULAINN, 4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab, Character.id.CUCHULAINN, 4)
dw Character.rapid_jab.ENABLED
OS.patch_end()
Character.table_patch_start(rapid_jab_unknown, Character.id.CUCHULAINN, 4)
dw 0x8014F5B0 // four button edges, enter from Attack12
OS.patch_end()
Character.edit_action(CUCHULAINN, 0xDD, 0x4, CuFlurry.beat_, CuFlurry.listen_, 0x800D8BB4, 0x800DDF44)
Character.edit_action(CUCHULAINN, 0xDE, 0x4, CuFlurry.beat_, CuFlurry.listen_, 0x800D8BB4, 0x800DDF44)
Character.edit_action(CUCHULAINN, 0xDF, 0x4, 0x800D94C4, 0, 0x800D8BB4, 0x800DDF44)
ChargeSmashAttacks.set_charged_smash_attacks(Character.id.CUCHULAINN, CuGuardData.charge_frames)

include "./air_data.asm"
Character.edit_action_parameters(CUCHULAINN, 0xD1, File.CUCHULAINN_ANIM_NAIR, CuAirData.nair, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xD2, File.CUCHULAINN_ANIM_FAIR, CuAirData.fair, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xD3, File.CUCHULAINN_ANIM_BAIR, CuAirData.bair, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xD4, File.CUCHULAINN_ANIM_UAIR, CuAirData.uair, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xD5, File.CUCHULAINN_ANIM_DAIR, CuAirData.dair, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xD6, File.CUCHULAINN_ANIM_LANDING_NAIR, CuAirData.landing_nair, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xD7, File.CUCHULAINN_ANIM_LANDING_FAIR, CuAirData.landing_fair, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xD8, File.CUCHULAINN_ANIM_LANDING_BAIR, CuAirData.landing_bair, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xD9, File.CUCHULAINN_ANIM_LANDING_UAIR, CuAirData.landing_uair, 0x1)
Character.edit_action_parameters(CUCHULAINN, 0xDA, File.CUCHULAINN_ANIM_LANDING_DAIR, CuAirData.landing_dair, 0x1)

include "./watch_data.asm"
