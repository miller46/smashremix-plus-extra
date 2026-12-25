scope GyaradosGrabsData {
    grab:
    Moveset.END_HITBOXES()
    Moveset.THROW_DATA(abort_descriptor)
    Moveset.WAIT(8)
    Moveset.SFX(0x29)
    Moveset.WAIT(2)
    Moveset.HITBOX(5,0,0,0,44,289,349,1,1,0,0,0,0,0,0,100,281,0,1)
    Moveset.HITBOX(10,1,0,0,0,0,244,1,1,0,0,0,0,0,0,100,281,0,1)
    Moveset.HITBOX(5,2,0,0,20,533,381,1,1,0,0,0,0,0,0,100,281,0,1)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.END()
    grab_pull:
    Moveset.END_HITBOXES()
    Moveset.THROW_DATA(abort_descriptor)
    Moveset.WAIT(5)
    Moveset.SFX(0x29)
    Moveset.END()
    throw_f:
    Moveset.END_HITBOXES()
    Moveset.THROW_DATA(throw_f_descriptor)
    Moveset.WAIT(16)
    Moveset.SFX(0x29)
    Moveset.WAIT(3)
    Moveset.SFX(0x29)
    Moveset.CREATE_GFX(0,18,0,12,96,16,0,22)
    Moveset.WAIT(1)
    dw 0x5C000001 // native release latch; actor-facing flag1 remains clear
    Moveset.END()
    throw_b:
    Moveset.END_HITBOXES()
    Moveset.THROW_DATA(throw_b_descriptor)
    Moveset.WAIT(15)
    Moveset.SFX(0x29)
    Moveset.CREATE_GFX(0,18,0,12,96,16,0,22)
    Moveset.WAIT(3)
    Moveset.SFX(0x29)
    Moveset.WAIT(4)
    dw 0x5C000002 // native release latch; actor-facing flag1 remains clear
    Moveset.END()
    abort_descriptor:
    dw -1,0,361,0,0,20,0
    dw -1,0,361,0,0,20,0
    throw_f_descriptor:
    dw 0x34,14,50,80,0,40,0
    dw -1,0,361,0,0,20,0 // interrupted native release: no damage
    throw_b_descriptor:
    dw 0x34,16,45,83,0,45,0
    dw -1,0,361,0,0,20,0 // interrupted native release: no damage
}
