scope GyaradosDashData {
    dash_attack:
    dw 0x50000000
    Moveset.END_HITBOXES()
    Moveset.WAIT(6)
    dw 0x98004C00,0,0,0
    Moveset.WAIT(1)
    Moveset.SFX(0x29)
    Moveset.WAIT(2)
    Moveset.HITBOX(10,0,0,0,-18,2,246,1,1,14,0,0,1,27,0,81,50,0,2)
    Moveset.HITBOX(12,1,0,0,-83,99,290,1,1,13,0,0,1,27,0,81,50,0,2)
    Moveset.HITBOX(5,2,0,0,28,241,392,1,1,12,0,0,1,27,0,81,50,0,2)
    Moveset.HITBOX(5,3,0,0,21,519,372,1,1,13,0,0,1,27,0,81,50,0,2)
    Moveset.WAIT(8)
    Moveset.END_HITBOXES()
    Moveset.END()
}
Character.edit_action_parameters(GYARADOS,0xC0,File.GYARADOS_ANIM_DASH_ATTACK,GyaradosDashData.dash_attack,0x40000001)
