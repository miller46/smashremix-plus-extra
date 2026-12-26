// Driving knee. The original TransN controls dash travel.
scope SubZeroDashData {
    dash_attack:
    Moveset.END_HITBOXES()
    Moveset.WAIT(9)
    Moveset.HITBOX(26, 0, 0, 0, 0, 0, 95, 1, 1, 10, 0, 0, 1, 25, 0, 80, 50, 1, 1)
    Moveset.HITBOX(0, 1, 0, 0, 307, 211, 125, 1, 1, 10, 0, 0, 1, 25, 0, 80, 50, 1, 1)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.END()
}
// Parameter-only edit: native C0 main/interrupt/physics/map stay exact.
Character.edit_action_parameters(SUBZERO,0xC0,File.SUBZERO_ANIM_DASH_ATTACK,SubZeroDashData.dash_attack,0x40000001)
