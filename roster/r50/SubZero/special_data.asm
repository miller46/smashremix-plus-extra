// Original finite physical Slide/recovery; no source-game timing or ice damage claim.
scope SubZeroSpecialData {
    slide_ground:
    Moveset.END_HITBOXES()
    Moveset.WAIT(6)
    Moveset.HITBOX(28, 0, 0, 28, -2, -2, 87, 1, 1, 10, 0, 0, 1, 35, 0, 80, 30, 1, 2)
    Moveset.HITBOX(0, 1, 0, 0, 93, 213, 96, 1, 1, 10, 0, 0, 1, 35, 0, 80, 30, 1, 2)
    Moveset.WAIT(15)
    Moveset.END_HITBOXES()
    Moveset.END()
    slide_air_whiff:
    Moveset.END_HITBOXES()
    Moveset.END()
    usp_ground:
    Moveset.END_HITBOXES()
    Moveset.WAIT(6)
    Moveset.SFX(Freeze.FGM.ICE_HIT)
    Moveset.HITBOX(16, 0, 0, 18, -4, 4, 98, 1, 1, 9, 0, 0, 1, 36, 0, 90, 80, 0, 2)
    Moveset.HITBOX(15, 1, 0, 36, 0, 0, 92, 1, 1, 9, 0, 0, 1, 36, 0, 90, 80, 0, 2)
    Moveset.WAIT(11)
    Moveset.END_HITBOXES()
    Moveset.END()
    usp_air:
    Moveset.END_HITBOXES()
    Moveset.WAIT(6)
    Moveset.SFX(Freeze.FGM.ICE_HIT)
    Moveset.HITBOX(16, 0, 0, 18, -4, 4, 98, 1, 1, 9, 0, 0, 1, 36, 0, 90, 80, 0, 2)
    Moveset.HITBOX(15, 1, 0, 36, 0, 0, 92, 1, 1, 9, 0, 0, 1, 36, 0, 90, 80, 0, 2)
    Moveset.WAIT(11)
    Moveset.END_HITBOXES()
    Moveset.END()
    fall_special:
    Moveset.END_HITBOXES()
    Moveset.END()
    landing_special:
    Moveset.END_HITBOXES()
    Moveset.END()
    slide_speed:
    float32 84.0
    rise_velocity:
    float32 16.0,90.0
    fall_drift:
    float32 0.65
    landing_speed:
    float32 1.0
}
