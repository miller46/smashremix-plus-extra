// Driving knee. The original TransN controls dash travel.
scope ScorpionDashData {
    dash_attack:
    Moveset.END_HITBOXES()
    Moveset.WAIT(8)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(26, 0, 0, 0, 0, 0, 95, 1, 1, 10, 0, 0, 1, 25, 0, 80, 45, 1, 1)
    Moveset.HITBOX(0, 1, 0, 0, 284, 211, 125, 1, 1, 10, 0, 0, 1, 25, 0, 80, 45, 1, 1)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.END()
}
