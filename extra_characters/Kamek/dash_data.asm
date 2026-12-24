scope KamekDashData {
    dash_attack:
    dw 0x50000000
    Moveset.END_HITBOXES()
    Moveset.WAIT(6)
    dw 0x98004C00,0,0,0
    Moveset.WAIT(1)
    Moveset.SFX(0x29)
    Moveset.WAIT(2)
    Moveset.HITBOX(16,0,0,-206,-92,6,118,1,1,10,0,2,1,27,0,81,50,2,2)
    Moveset.HITBOX(16,1,0,-78,-35,2,117,1,1,9,0,0,1,27,0,81,50,0,2)
    Moveset.HITBOX(16,2,0,0,0,0,126,1,1,8,0,0,1,27,0,81,50,0,2)
    Moveset.HITBOX(6,3,0,0,20,84,143,1,1,8,0,0,1,27,0,81,50,0,2)
    Moveset.WAIT(8)
    Moveset.END_HITBOXES()
    Moveset.END()
}
Character.edit_action_parameters(KAMEK,0xC0,File.KAMEK_ANIM_DASH_ATTACK,KamekDashData.dash_attack,0x40000001)
