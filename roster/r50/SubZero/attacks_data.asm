// Alternating high punches with angled kicks, rising elbow and low front kick.
scope SubZeroAttacksData {
    jab_1:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(4)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(10, 0, 0, 18, -4, 2, 82, 1, 1, 3, 0, 0, 1, 12, 0, 35, 65, 0, 1)
    Moveset.HITBOX(10, 1, 0, -16, 52, -57, 93, 1, 1, 3, 0, 0, 1, 12, 0, 35, 65, 0, 1)
    Moveset.WAIT(3)
    Moveset.END_HITBOXES()
    Moveset.WAIT(3)
    dw 0x58000001
    Moveset.END()
    jab_2:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(4)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(16, 0, 0, 18, -4, 4, 82, 1, 1, 3, 0, 0, 1, 12, 0, 35, 65, 0, 1)
    Moveset.HITBOX(16, 1, 0, -37, 56, 26, 93, 1, 1, 3, 0, 0, 1, 12, 0, 35, 65, 0, 1)
    Moveset.WAIT(3)
    Moveset.END_HITBOXES()
    Moveset.END()
    ftilt_high:
    Moveset.END_HITBOXES()
    Moveset.WAIT(10)
    Moveset.HITBOX(28, 0, 0, 28, -2, -2, 90, 1, 1, 9, 0, 0, 1, 30, 0, 85, 55, 1, 2)
    Moveset.HITBOX(0, 1, 0, 0, 390, 246, 119, 1, 1, 9, 0, 0, 1, 30, 0, 85, 55, 1, 2)
    Moveset.HITBOX(0, 2, 0, 0, 470, 382, 121, 1, 1, 9, 0, 0, 1, 30, 0, 85, 55, 1, 2)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.END()
    ftilt:
    Moveset.END_HITBOXES()
    Moveset.WAIT(10)
    Moveset.HITBOX(28, 0, 0, 28, -2, -2, 90, 1, 1, 9, 0, 0, 1, 30, 0, 85, 40, 1, 2)
    Moveset.HITBOX(0, 1, 0, 0, 295, 246, 119, 1, 1, 9, 0, 0, 1, 30, 0, 85, 40, 1, 2)
    Moveset.HITBOX(0, 2, 0, 0, 354, 382, 121, 1, 1, 9, 0, 0, 1, 30, 0, 85, 40, 1, 2)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.END()
    ftilt_low:
    Moveset.END_HITBOXES()
    Moveset.WAIT(10)
    Moveset.HITBOX(28, 0, 0, 28, -2, -2, 90, 1, 1, 9, 0, 0, 1, 30, 0, 85, 30, 1, 2)
    Moveset.HITBOX(0, 1, 0, 0, 196, 246, 119, 1, 1, 9, 0, 0, 1, 30, 0, 85, 30, 1, 2)
    Moveset.HITBOX(0, 2, 0, 0, 232, 382, 121, 1, 1, 9, 0, 0, 1, 30, 0, 85, 30, 1, 2)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.END()
    utilt:
    Moveset.END_HITBOXES()
    Moveset.WAIT(11)
    Moveset.HITBOX(15, 0, 0, 0, 0, 0, 95, 1, 1, 12, 0, 0, 1, 35, 0, 90, 90, 0, 2)
    Moveset.HITBOX(15, 1, 0, -90, -28, 95, 100, 1, 1, 12, 0, 0, 1, 35, 0, 90, 90, 0, 2)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.END()
    dtilt:
    Moveset.END_HITBOXES()
    Moveset.WAIT(9)
    Moveset.HITBOX(23, 0, 0, 28, -2, 5, 88, 1, 1, 8, 0, 0, 1, 25, 0, 70, 70, 1, 2)
    Moveset.HITBOX(0, 1, 0, 0, 115, 242, 94, 1, 1, 8, 0, 0, 1, 25, 0, 70, 70, 1, 2)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.END()
}
