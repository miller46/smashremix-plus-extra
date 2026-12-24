scope KamekHex {
    burst:
    Moveset.END_HITBOXES()
    Moveset.WAIT(3)
    Moveset.CREATE_GFX(16,31,0,0,0,4,4,4)
    Moveset.WAIT(4)
    Moveset.SFX(KamekSounds.FGM.GLYPH)
    Moveset.CREATE_GFX(6,0x6A,0,0,180,6,6,6)
    Moveset.CREATE_GFX(6,0x6A,0,0,-180,6,6,6)
    Moveset.HITBOX(6,0,0,0,0,162,195,1,1,11,1,2,1,45,0,81,68,2,2)
    Moveset.HITBOX(6,1,0,0,0,-162,195,1,1,11,1,2,1,45,0,81,68,2,2)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.END()
}
