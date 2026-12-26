// Original Scorpion power/flying attacks. Actual saved limb geometry.
scope ScorpionCombatData {
    fsmash:
    Moveset.END_HITBOXES()
    Moveset.WAIT(14)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(28, 0, 0, 24, 7, 0, 90, 1, 1, 14, 0, 0, 1, 30, 0, 95, 40, 1, 2)
    Moveset.HITBOX(0, 1, 0, 0, 295, 246, 119, 1, 1, 14, 0, 0, 1, 30, 0, 95, 40, 1, 2)
    Moveset.HITBOX(0, 2, 0, 0, 354, 350, 121, 1, 1, 14, 0, 0, 1, 30, 0, 95, 40, 1, 2)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.END()
    usmash:
    Moveset.END_HITBOXES()
    Moveset.WAIT(12)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(16, 0, 0, 18, 0, 4, 94, 1, 1, 14, 0, 0, 1, 30, 0, 95, 90, 0, 2)
    Moveset.HITBOX(16, 1, 0, 47, -55, -5, 100, 1, 1, 14, 0, 0, 1, 30, 0, 95, 90, 0, 2)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.END()
    dsmash:
    Moveset.END_HITBOXES()
    Moveset.WAIT(12)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(28, 0, 0, 24, 7, 0, 89, 1, 1, 11, 0, 0, 1, 25, 0, 90, 45, 1, 2)
    Moveset.HITBOX(0, 1, 0, 0, 97, 220, 90, 1, 1, 11, 0, 0, 1, 25, 0, 90, 45, 1, 2)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.WAIT(8)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(28, 0, 0, 24, 7, 0, 89, 1, 1, 11, 0, 0, 1, 25, 0, 90, 135, 1, 2)
    Moveset.HITBOX(0, 1, 0, 0, 97, -220, 90, 1, 1, 11, 0, 0, 1, 25, 0, 90, 135, 1, 2)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.END()
    nair:
    Moveset.END_HITBOXES()
    dw 0x58000000 // native early autocancel
    Moveset.WAIT(3)
    dw 0x58000064 // native100: own finite landing
    Moveset.WAIT(3)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(16, 0, 0, 18, 0, 4, 91, 1, 1, 7, 0, 0, 1, 20, 0, 80, 50, 0, 1)
    Moveset.HITBOX(15, 1, 0, 50, 0, 0, 85, 1, 1, 7, 0, 0, 1, 20, 0, 80, 50, 0, 1)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.WAIT(12)
    dw 0x58000000 // native late autocancel
    Moveset.END()
    fair:
    Moveset.END_HITBOXES()
    dw 0x58000000 // native early autocancel
    Moveset.WAIT(4)
    dw 0x58000064 // native100: own finite landing
    Moveset.WAIT(4)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(28, 0, 0, 24, 7, 0, 91, 1, 1, 10, 0, 0, 1, 24, 0, 90, 40, 1, 1)
    Moveset.HITBOX(26, 1, 0, 50, 0, 0, 85, 1, 1, 10, 0, 0, 1, 24, 0, 90, 40, 1, 1)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.WAIT(14)
    dw 0x58000000 // native late autocancel
    Moveset.END()
    bair:
    Moveset.END_HITBOXES()
    dw 0x58000000 // native early autocancel
    Moveset.WAIT(4)
    dw 0x58000064 // native100: own finite landing
    Moveset.WAIT(3)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(28, 0, 0, 24, 7, 0, 91, 1, 1, 11, 0, 0, 1, 25, 0, 90, 35, 1, 1)
    Moveset.HITBOX(26, 1, 0, 50, 0, 0, 85, 1, 1, 11, 0, 0, 1, 25, 0, 90, 35, 1, 1)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.WAIT(15)
    dw 0x58000000 // native late autocancel
    Moveset.END()
    uair:
    Moveset.END_HITBOXES()
    dw 0x58000000 // native early autocancel
    Moveset.WAIT(3)
    dw 0x58000064 // native100: own finite landing
    Moveset.WAIT(3)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(28, 0, 0, 24, 7, 0, 91, 1, 1, 8, 0, 0, 1, 22, 0, 85, 85, 1, 1)
    Moveset.HITBOX(26, 1, 0, 50, 0, 0, 85, 1, 1, 8, 0, 0, 1, 22, 0, 85, 85, 1, 1)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.WAIT(11)
    dw 0x58000000 // native late autocancel
    Moveset.END()
    dair:
    Moveset.END_HITBOXES()
    dw 0x58000000 // native early autocancel
    Moveset.WAIT(6)
    dw 0x58000064 // native100: own finite landing
    Moveset.WAIT(4)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(16, 0, 0, 18, 0, 4, 91, 1, 1, 11, 0, 0, 1, 20, 0, 75, 270, 0, 1)
    Moveset.HITBOX(15, 1, 0, 50, 0, 0, 85, 1, 1, 11, 0, 0, 1, 20, 0, 75, 270, 0, 1)
    Moveset.WAIT(7)
    Moveset.END_HITBOXES()
    Moveset.WAIT(15)
    dw 0x58000000 // native late autocancel
    Moveset.END()
    landing_nair:
    Moveset.END_HITBOXES()
    Moveset.END()
    landing_fair:
    Moveset.END_HITBOXES()
    Moveset.END()
    landing_bair:
    Moveset.END_HITBOXES()
    Moveset.END()
    landing_uair:
    Moveset.END_HITBOXES()
    Moveset.END()
    landing_dair:
    Moveset.END_HITBOXES()
    Moveset.END()
}
