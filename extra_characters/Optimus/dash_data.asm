// Cab guard forearm and fist; same group0, one hit per finite window.
scope OptimusDashData {
    dash_attack:
    Moveset.END_HITBOXES()
    Moveset.WAIT(8)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(15,0,0,46,-4,-2,69,1,1,13,0,0,1,27,0,80,45,0,1)
    Moveset.HITBOX(16,1,0,34,0,0,61,1,1,13,0,0,1,27,0,80,45,0,1)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.END()
}
