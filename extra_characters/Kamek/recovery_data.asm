scope KamekRecoveryData {
    usp_ground:
    Moveset.END_HITBOXES()
    Moveset.WAIT(8)
    Moveset.SFX(KamekSounds.FGM.GLYPH)
    Moveset.CREATE_GFX(16,0x7B,-206,-92,6,5,5,5)
    Moveset.HITBOX(16,0,0,-206,-92,6,148,1,1,11,0,2,1,32,0,85,78,0,2)
    Moveset.HITBOX(16,1,0,0,0,0,176,1,1,9,0,0,1,30,0,85,80,0,2)
    Moveset.HITBOX(6,2,0,48,22,7,168,1,1,7,0,0,1,30,0,85,80,0,2)
    Moveset.WAIT(10)
    Moveset.END_HITBOXES()
    Moveset.END()
    usp_air:
    Moveset.END_HITBOXES()
    Moveset.WAIT(8)
    Moveset.SFX(KamekSounds.FGM.GLYPH)
    Moveset.CREATE_GFX(16,0x7B,-206,-92,6,5,5,5)
    Moveset.HITBOX(16,0,0,-206,-92,6,148,1,1,11,0,2,1,32,0,85,78,0,2)
    Moveset.HITBOX(16,1,0,0,0,0,176,1,1,9,0,0,1,30,0,85,80,0,2)
    Moveset.HITBOX(6,2,0,48,22,7,168,1,1,7,0,0,1,30,0,85,80,0,2)
    Moveset.WAIT(10)
    Moveset.END_HITBOXES()
    Moveset.END()
    fall_special:
    Moveset.END_HITBOXES()
    Moveset.END()
    landing_special:
    Moveset.END_HITBOXES()
    Moveset.END()
    rise_velocity:
    float32 0.46,86.0
    fall_drift:
    float32 0.76
    landing_speed:
    float32 1.0
}
