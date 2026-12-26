scope RodmanCombatData {
    fsmash:
    Moveset.END_HITBOXES()
    Moveset.WAIT(14)
    Moveset.SFX(RodmanSounds.FGM.BOUNCE)
    Moveset.HITBOX(16,0,0,17,0,0,39,1,1,15,0,0,1,33,0,94,38,0,2)
    Moveset.HITBOX(10,1,0,17,0,0,39,1,1,15,0,0,1,33,0,94,38,0,2)
    Moveset.HITBOX(15,2,0,46,0,0,58,1,1,15,0,0,1,33,0,94,38,0,2)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.END()
    usmash:
    Moveset.END_HITBOXES()
    Moveset.WAIT(12)
    Moveset.SFX(RodmanSounds.FGM.BOUNCE)
    Moveset.HITBOX(10,0,0,17,0,0,39,1,1,14,0,0,1,32,0,96,87,0,2)
    Moveset.HITBOX(16,1,0,17,0,0,39,1,1,14,0,0,1,32,0,96,87,0,2)
    Moveset.HITBOX(9,2,0,46,0,0,58,1,1,14,0,0,1,32,0,96,87,0,2)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.END()
    dsmash:
    Moveset.END_HITBOXES()
    Moveset.WAIT(12)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(23,0,0,24,0,0,48,1,1,11,0,0,1,27,0,91,35,1,2)
    Moveset.HITBOX(21,1,0,46,0,0,58,1,1,11,0,0,1,27,0,91,35,1,2)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.WAIT(7)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(28,0,0,24,0,0,48,1,1,12,0,0,1,27,0,91,137,1,2)
    Moveset.HITBOX(26,1,0,46,0,0,58,1,1,12,0,0,1,27,0,91,137,1,2)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.END()
    nair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(3)
    dw 0x58000064
    Moveset.WAIT(2)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(9,0,0,46,0,0,58,1,1,7,0,0,1,20,0,75,53,0,1)
    Moveset.HITBOX(15,1,0,46,0,0,58,1,1,7,0,0,1,20,0,75,53,0,1)
    Moveset.HITBOX(6,2,0,12,0,0,73,1,1,7,0,0,1,20,0,75,53,0,1)
    Moveset.WAIT(8)
    Moveset.END_HITBOXES()
    Moveset.WAIT(7)
    dw 0x58000000
    Moveset.END()
    landing_nair:
    Moveset.END_HITBOXES()
    Moveset.END()
    fair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(3)
    dw 0x58000064
    Moveset.WAIT(7)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(16,0,0,17,0,0,39,1,1,12,0,0,1,23,0,84,280,0,2)
    Moveset.HITBOX(15,1,0,46,0,0,58,1,1,12,0,0,1,23,0,84,280,0,2)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.WAIT(14)
    dw 0x58000000
    Moveset.END()
    landing_fair:
    Moveset.END_HITBOXES()
    Moveset.END()
    bair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(3)
    dw 0x58000064
    Moveset.WAIT(4)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(16,0,0,17,0,0,39,1,1,11,0,0,1,30,0,90,42,0,2)
    Moveset.HITBOX(15,1,0,46,0,0,58,1,1,11,0,0,1,30,0,90,42,0,2)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.WAIT(11)
    dw 0x58000000
    Moveset.END()
    landing_bair:
    Moveset.END_HITBOXES()
    Moveset.END()
    uair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(3)
    dw 0x58000064
    Moveset.WAIT(3)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(10,0,0,17,0,0,39,1,1,9,0,0,1,28,0,83,87,0,1)
    Moveset.HITBOX(9,1,0,46,0,0,58,1,1,9,0,0,1,28,0,83,87,0,1)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.WAIT(8)
    dw 0x58000000
    Moveset.END()
    landing_uair:
    Moveset.END_HITBOXES()
    Moveset.END()
    dair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(3)
    dw 0x58000064
    Moveset.WAIT(8)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(28,0,0,24,0,0,48,1,1,12,0,0,1,19,0,84,270,1,2)
    Moveset.HITBOX(26,1,0,46,0,0,58,1,1,12,0,0,1,19,0,84,270,1,2)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.WAIT(15)
    dw 0x58000000
    Moveset.END()
    landing_dair:
    Moveset.END_HITBOXES()
    Moveset.END()
}
