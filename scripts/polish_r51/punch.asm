    // Two distinct contacts on Gengar's own glove nodes. The second
    // punch gets an ice crack without applying a repeatable freeze.
    JabPair:
    Moveset.AFTER(3)
    Moveset.SFX(0x2B)
    Moveset.AFTER(4)
    Moveset.HITBOX(9, 0, 0, 3, -1, -6, 110, 1, 1, 3, 0, 0, 1, 8, 18, 22, 74, 0, 1)
    Moveset.HITBOX(8, 1, 0, 0, 0, 0, 87, 1, 1, 3, 0, 0, 1, 8, 18, 22, 74, 0, 1)
    Moveset.AFTER(6)
    Moveset.END_HITBOXES()
    Moveset.AFTER(10)
    Moveset.SFX(Freeze.FGM.ICE_HIT)
    Moveset.HITBOX(17, 0, 0, 3, -1, 6, 118, 1, 1, 5, 0, 0, 1, 22, 0, 75, 48, 0, 2)
    Moveset.HITBOX(16, 1, 0, 0, 0, 0, 90, 1, 1, 5, 0, 0, 1, 22, 0, 75, 48, 0, 2)
    Moveset.AFTER(12)
    Moveset.END_HITBOXES()
    Moveset.AFTER(14)
    dw 0x58000001
    Moveset.END()
