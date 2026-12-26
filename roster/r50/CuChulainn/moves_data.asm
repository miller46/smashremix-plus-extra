// Generated from saved owned Cu Chulainn Actions and actual native prop geometry.
// Charge is a Smash adaptation; no historical reconstruction or game-rip motion claim.
scope CuMovesData {
    constant SPEAR_DURATION(38)
    constant SPEAR_RELEASE(12)
    constant LIFETIME(48)
    constant MOUNT_START_DURATION(20)
    constant MOUNT_RUN_DURATION(36)
    constant MOUNT_END_DURATION(24)
    constant MOUNT_WHIFF_DURATION(20)
    constant MOUNT_SHOW(6)
    constant MOUNT_HIDE(8)
    constant ASCENT_DURATION(36)
    constant ASCENT_LAUNCH(5)
    constant ROOT_STRUCT_OFFSET(2296)
    constant HAND_STRUCT_OFFSET(2344)
    constant PROBE_COUNT(3)
    constant PROBE_HEIGHT_COUNT(6)
    constant HAND_EMPTY_DISPLAY(152696)
    constant HAND_LANCE_DISPLAY(253912)
    constant HAND_MOTE_DISPLAY(254056)
    constant HAND_TIDE_DISPLAY(254080)
    constant HAND_CREST_DISPLAY(254104)
    constant VEHICLE_DISPLAY_0(253936)
    constant VEHICLE_DISPLAY_1(253976)
    constant VEHICLE_DISPLAY_2(254016)
    spear_grip:
    float32 0.06578689813613892,-5.752527236938477,-1.7041568756103516
    spear_velocity:
    float32 58.0,0.0
    spear_attack_offset:
    float32 440,0,1
    spear_attack_radius:
    float32 51
    spear_map_bounds:
    float32 108,0,-103,538
    default_actor_scale:
    float32 1.0499999523162842
    launch_velocity:
    float32 19.0,96.0
    charge_speed:
    float32 52.0
    dismount_speed:
    float32 16.0
    fall_drift:
    float32 0.6
    landing_speed:
    float32 0.7
    vehicle_hurt_offset:
    float32 0.0,-227.5,188.0
    vehicle_hurt_size:
    float32 416.0,439.0,814.0
    probe_distances:
    float32 -121,288.0,697
    probe_heights:
    float32 5.75,90.35,174.95,259.55,344.15,428.75
    probe_floor_origin:
    float32 40.0
    probe_floor_limit:
    float32 80.0
    half_turn:
    float32 3.141592653589793
    OS.align(4)
    empty_moveset:
    dw 0
    charge_moveset:
    Moveset.VOICE(CuChulainn.FGM.CHARIOT)
    Moveset.END_HITBOXES()
    Moveset.HITBOX(16,0,0,-536,14,-90,62,1,1,16,0,0,1,55,0,75,35,0,2)
    Moveset.HITBOX(4,1,0,0,-327,149,313,1,1,8,0,0,1,35,0,55,35,0,2)
    Moveset.HITBOX(4,2,0,116,-271,349,368,1,1,8,0,0,1,35,0,55,35,0,2)
    Moveset.HITBOX(4,3,0,-117,-270,300,376,1,1,8,0,0,1,35,0,55,35,0,2)
    Moveset.WAIT(36)
    Moveset.END_HITBOXES()
    Moveset.END()
    constant THRUST_WIND_DURATION(6)
    constant THRUST_MAX_CHARGE(30)
    constant THRUST_TAP_DURATION(20)
    constant THRUST_FULL_DURATION(30)
    thrust_wind_moveset:
    Moveset.END_HITBOXES()
    Moveset.END()
    thrust_hold_moveset:
    Moveset.WAIT(30)
    Moveset.SFX(0x528)
    Moveset.CREATE_GFX(16,31,-412,10,-70,20,20,20)
    Moveset.END()
    thrust_tap_moveset:
    Moveset.END_HITBOXES()
    Moveset.WAIT(2)
    Moveset.SFX(0x2B)
    Moveset.WAIT(2)
    Moveset.HITBOX(16,0,0,-412,10,-70,105,1,1,17,0,0,1,55,0,106,35,0,2)
    Moveset.HITBOX(16,1,0,-278,-13,-20,103,1,1,15,0,0,1,55,0,106,35,0,2)
    Moveset.HITBOX(16,2,0,-85,-40,35,130,1,1,15,0,0,1,55,0,106,35,0,2)
    Moveset.HITBOX(16,3,0,147,-60,84,143,1,1,15,0,0,1,55,0,106,35,0,2)
    Moveset.WAIT(3)
    Moveset.END_HITBOXES()
    Moveset.END()
    thrust_full_moveset:
    Moveset.END_HITBOXES()
    Moveset.WAIT(4)
    Moveset.VOICE(CuChulainn.FGM.SPEAR)
    Moveset.WAIT(2)
    Moveset.CREATE_GFX(16,31,-412,10,-70,20,20,20)
    Moveset.HITBOX(16,0,0,-412,10,-70,110,1,1,28,0,0,1,48,0,120,35,0,2)
    Moveset.HITBOX(16,1,0,-258,-16,-16,115,1,1,26,0,0,1,48,0,120,35,0,2)
    Moveset.HITBOX(16,2,0,-35,-45,40,139,1,1,26,0,0,1,48,0,120,35,0,2)
    Moveset.HITBOX(16,3,0,221,-68,97,161,1,1,26,0,0,1,48,0,120,35,0,2)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.END()
    ascent_moveset:
    Moveset.END_HITBOXES()
    Moveset.WAIT(4)
    Moveset.VOICE(CuChulainn.FGM.RISE)
    Moveset.WAIT(2)
    Moveset.CREATE_GFX(16,31,-412,10,-70,20,20,20)
    Moveset.HITBOX(16,0,0,-412,10,-70,78,1,1,13,0,0,1,54,0,78,79,0,2)
    Moveset.HITBOX(16,1,0,-294,5,-49,90,1,1,9,0,0,1,54,0,60,79,0,2)
    Moveset.HITBOX(16,2,0,-175,1,-30,90,1,1,9,0,0,1,54,0,60,79,0,2)
    Moveset.HITBOX(16,3,0,-54,-4,-11,90,1,1,9,0,0,1,54,0,60,79,0,2)
    Moveset.WAIT(10)
    Moveset.END_HITBOXES()
    Moveset.END()
}
