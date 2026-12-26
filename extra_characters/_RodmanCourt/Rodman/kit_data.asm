// Joint 4 is the non-rotating body root. The two low hitboxes follow the hardwood.
scope RodmanKitData {
    jab_1:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(5)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(10,0,0,16,0,0,58,1,1,3,0,0,1,11,0,32,69,0,1)
    Moveset.HITBOX(9,1,0,48,0,0,67,1,1,3,0,0,1,11,0,32,69,0,1)
    Moveset.WAIT(3)
    Moveset.END_HITBOXES()
    Moveset.WAIT(6)
    dw 0x58000001
    Moveset.END()
    jab_2:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(6)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(16,0,0,16,0,0,60,1,1,3,0,0,1,11,0,32,69,0,1)
    Moveset.HITBOX(15,1,0,46,0,0,65,1,1,3,0,0,1,11,0,32,69,0,1)
    Moveset.WAIT(3)
    Moveset.END_HITBOXES()
    Moveset.WAIT(6)
    dw 0x58000001
    Moveset.END()
    jab_3:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(9)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(10,0,0,16,0,0,54,1,1,6,0,0,1,31,0,78,39,0,2)
    Moveset.HITBOX(16,1,0,16,0,0,54,1,1,6,0,0,1,31,0,78,39,0,2)
    Moveset.HITBOX(9,2,0,44,0,0,63,1,1,6,0,0,1,31,0,78,39,0,2)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.WAIT(13)
    dw 0x58000001
    Moveset.END()
    boxout_ground:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(9)
    Moveset.SFX(0x002B)
    Moveset.WAIT(4)
    Moveset.HITBOX(16,0,0,-8,-65,-21,112,1,1,13,0,0,1,35,0,82,68,0,2)
    Moveset.HITBOX(15,1,0,46,0,0,71,1,1,13,0,0,1,35,0,82,68,0,2)
    Moveset.WAIT(3)
    Moveset.SFX(RodmanSounds.FGM.BOUNCE)
    Moveset.SCREEN_SHAKE(0)
    Moveset.HITBOX(4,2,0,0,-338,148,158,1,1,13,0,0,1,35,0,82,68,0,2)
    Moveset.HITBOX(4,3,0,0,-338,-142,151,1,1,13,0,0,1,35,0,82,108,0,2)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.WAIT(18)
    dw 0x58000001
    Moveset.END()
    boxout_air:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(9)
    Moveset.SFX(0x002B)
    Moveset.WAIT(4)
    Moveset.HITBOX(16,0,0,-8,-65,-21,112,1,1,13,0,0,1,35,0,82,270,0,2)
    Moveset.HITBOX(15,1,0,46,0,0,71,1,1,13,0,0,1,35,0,82,270,0,2)
    Moveset.WAIT(3)
    Moveset.SFX(RodmanSounds.FGM.BOUNCE)
    Moveset.SCREEN_SHAKE(0)
    Moveset.HITBOX(4,2,0,0,-338,148,158,1,1,13,0,0,1,35,0,82,68,0,2)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.WAIT(18)
    dw 0x58000001
    Moveset.END()
    inactive:
    Moveset.END_HITBOXES()
    Moveset.END()
}
