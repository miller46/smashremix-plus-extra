scope DragoniteBeam {
    burst:
    Moveset.END_HITBOXES()
    Moveset.WAIT(9)
    Moveset.CREATE_GFX(12,31,0,0,0,6,6,6)
    Moveset.WAIT(14)
    Moveset.SFX(DragoniteSounds.FGM.BEAM)
    Moveset.WAIT(4)
    Moveset.HITBOX(18,0,0,0,0,-145,510,1,1,29,0,2,1,46,0,106,39,2,2)
    Moveset.HITBOX(18,1,0,0,0,490,520,1,1,29,0,2,1,46,0,106,39,2,2)
    Moveset.HITBOX(18,2,0,0,0,1125,520,1,1,29,0,2,1,46,0,106,39,2,2)
    Moveset.HITBOX(18,3,0,0,0,1760,520,1,1,29,0,2,1,46,0,106,39,2,2)
    Moveset.WAIT(13)
    Moveset.END_HITBOXES()
    Moveset.END()
}
