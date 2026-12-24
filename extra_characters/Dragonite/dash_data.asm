scope DragoniteDashData {
    dash_attack:
    dw 0x50000000
    Moveset.END_HITBOXES()
    Moveset.WAIT(6)
    dw 0x98004C00,0,0,0
    Moveset.WAIT(1)
    Moveset.SFX(0x29)
    Moveset.WAIT(2)
    Moveset.HITBOX(16,0,0,0,0,0,227,1,1,14,0,0,1,27,0,81,50,0,2)
    Moveset.HITBOX(6,1,0,0,95,222,303,1,1,12,0,0,1,27,0,81,50,0,2)
    Moveset.HITBOX(5,2,0,0,-155,190,295,1,1,12,0,0,1,27,0,81,50,0,2)
    Moveset.HITBOX(12,3,0,0,77,128,277,1,1,14,0,0,1,27,0,81,50,0,2)
    Moveset.WAIT(8)
    Moveset.END_HITBOXES()
    Moveset.END()
}
Character.edit_action_parameters(DRAGONITE,0xC0,File.DRAGONITE_ANIM_DASH_ATTACK,DragoniteDashData.dash_attack,0x40000001)
