// Generated from saved acquired-mesh Zangief Actions; do not hand edit.
scope ZangiefMovesData {
    constant START_DURATION(28)
    constant GRAB_ON(6)
    constant GRAB_OFF(10)
    constant HOLD_DURATION(64)
    constant LIFT(6)
    constant DROP(24)
    constant LANDED_MIN(24)
    constant LARIAT_DURATION(43)
    constant LARIAT_LAUNCH(5)
    constant HAND_STRUCT_OFFSET(2344)
    constant HEAVY_STRUCT_OFFSET(2396)
    spd_lift:
    float32 0.0,68.0
    spd_drop:
    float32 -85.0
    lariat_lift:
    float32 14.0,76.0
    fall_drift:
    float32 0.6
    landing_speed:
    float32 0.6
    OS.align(4)
    abort_data:
    dw -1,0,361,0,0,20,0
    dw -1,0,361,0,0,20,0
    throw_data:
    dw 0x34,22,80,65,0,70,0
    dw -1,0,361,0,0,20,0
    start_moveset:
    Moveset.THROW_DATA(abort_data)
    Moveset.END_HITBOXES()
    Moveset.WAIT(6)
    Moveset.HITBOX(4,0,0,0,0,150,140,1,0,0,0,0,0,0,0,100,281,0,1)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.VOICE(Zangief.FGM.EFFORT)
    Moveset.END()
    miss_moveset:
    Moveset.WAIT(10)
    Moveset.VOICE(Zangief.FGM.EFFORT)
    Moveset.END()
    hold_moveset:
    Moveset.THROW_DATA(throw_data)
    Moveset.VOICE(Zangief.FGM.HEAVE)
    Moveset.END_HITBOXES()
    Moveset.END()
    empty_moveset:; dw 0
    sky_moveset:
    Moveset.END_HITBOXES()
    Moveset.WAIT(6)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(12,0,0,0,0,0,145,1,1,13,0,0,0,66,0,82,78,0,2)
    Moveset.HITBOX(10,1,0,0,0,0,118,1,1,13,0,0,0,66,0,82,78,0,2)
    Moveset.HITBOX(16,2,0,0,0,0,118,1,1,13,0,0,0,66,0,82,78,0,2)
    Moveset.HITBOX(6,3,0,0,0,0,134,1,1,13,0,0,0,66,0,82,78,0,2)
    Moveset.WAIT(12)
    Moveset.END_HITBOXES()
    Moveset.END()
    spin_moveset:
    Moveset.VOICE(Zangief.FGM.ROAR)
    Moveset.END_HITBOXES()
    Moveset.WAIT(8)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(10,0,0,0,0,0,137,1,1,14,0,0,0,42,0,95,39,0,2)
    Moveset.HITBOX(16,1,0,0,0,0,137,1,1,14,0,0,0,42,0,95,39,0,2)
    Moveset.HITBOX(9,2,0,0,0,0,140,1,1,14,0,0,0,42,0,95,39,0,2)
    Moveset.HITBOX(15,3,0,0,0,0,140,1,1,14,0,0,0,42,0,95,39,0,2)
    Moveset.WAIT(24)
    Moveset.END_HITBOXES()
    Moveset.END()
    short_moveset:
    Moveset.END_HITBOXES()
    Moveset.WAIT(8)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(10,0,0,0,0,0,125,1,1,11,0,0,0,39,0,86,44,0,2)
    Moveset.HITBOX(16,1,0,0,0,0,125,1,1,11,0,0,0,39,0,86,44,0,2)
    Moveset.HITBOX(9,2,0,0,0,0,128,1,1,11,0,0,0,39,0,86,44,0,2)
    Moveset.HITBOX(15,3,0,0,0,0,128,1,1,11,0,0,0,39,0,86,44,0,2)
    Moveset.WAIT(14)
    Moveset.END_HITBOXES()
    Moveset.END()
}
