// M06. Finite ground strikes. Native timing, contact groups and dash carry.
scope DrMundoDashData {
    dash_attack:
    dw 0x50000000
    Moveset.END_HITBOXES()
    Moveset.AFTER(6)
    dw 0x98004C00,0,0,0
    dw 0x4C000029
    Moveset.WAIT(3)
    Moveset.HITBOX(16, 0, 0, -13, -150, -56, 284, 1, 1, 12, 0, 0, 1, 30, 0, 80, 50, 5, 2)
    Moveset.HITBOX(0, 2, 0, 0, 298, 233, 132, 1, 1, 12, 0, 0, 1, 30, 0, 80, 50, 5, 2)
    Moveset.HITBOX(14,1,0,83,12,28,142,1,1,8,0,0,1,30,0,80,50,0,2)
    Moveset.WAIT(8)
    Moveset.END_HITBOXES()
    Moveset.WAIT(1)
    Moveset.CREATE_GFX(0,18,0,12,126,16,0,22)
    Moveset.END()
}
Character.edit_action_parameters(DRMUNDO,0xC0,File.DRMUNDO_ANIM_DASH_ATTACK,DrMundoDashData.dash_attack,0x40000001)
