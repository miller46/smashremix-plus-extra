// Original Zangief power/flying attacks. Actual saved limb geometry.
scope ZangiefCombatData {
    fsmash:
    Moveset.VOICE(Zangief.FGM.EFFORT)
    Moveset.END_HITBOXES()
    Moveset.WAIT(14)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(16,0,0,0,0,0,151,1,1,19,0,0,1,45,0,96,39,0,2)
    Moveset.HITBOX(15,1,0,0,0,0,151,1,1,19,0,0,1,45,0,96,39,0,2)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.END()
    usmash:
    Moveset.END_HITBOXES()
    Moveset.WAIT(12)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(28,0,0,0,0,0,148,1,1,18,0,0,1,45,0,98,83,1,2)
    Moveset.HITBOX(26,1,0,0,0,0,148,1,1,18,0,0,1,45,0,98,83,1,2)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.END()
    dsmash:
    Moveset.END_HITBOXES()
    Moveset.WAIT(12)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(28,0,0,0,0,0,133,1,1,16,0,0,1,48,0,87,27,1,2)
    Moveset.HITBOX(26,1,0,0,0,0,133,1,1,16,0,0,1,48,0,87,27,1,2)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.WAIT(8)
    Moveset.HITBOX(23,0,0,0,0,0,131,1,1,15,0,0,1,49,0,87,31,1,2)
    Moveset.HITBOX(21,1,0,0,0,0,131,1,1,15,0,0,1,49,0,87,31,1,2)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.END()
    nair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(3)
    dw 0x58000064
    Moveset.WAIT(3)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(9,0,0,0,0,0,147,1,1,11,0,0,1,40,0,81,58,0,1)
    Moveset.HITBOX(10,1,0,0,0,0,147,1,1,11,0,0,1,40,0,81,58,0,1)
    Moveset.HITBOX(15,2,0,0,0,0,147,1,1,11,0,0,1,40,0,81,58,0,1)
    Moveset.HITBOX(16,3,0,0,0,0,147,1,1,11,0,0,1,40,0,81,58,0,1)
    Moveset.WAIT(15)
    Moveset.END_HITBOXES()
    Moveset.WAIT(5)
    dw 0x58000000
    Moveset.END()
    fair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(4)
    dw 0x58000064
    Moveset.WAIT(5)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(23,0,0,0,0,0,126,1,1,15,0,0,1,43,0,94,36,1,2)
    Moveset.HITBOX(28,1,0,0,0,0,126,1,1,15,0,0,1,43,0,94,36,1,2)
    Moveset.HITBOX(21,2,0,0,0,0,126,1,1,15,0,0,1,43,0,94,36,1,2)
    Moveset.HITBOX(26,3,0,0,0,0,126,1,1,15,0,0,1,43,0,94,36,1,2)
    Moveset.WAIT(12)
    Moveset.END_HITBOXES()
    Moveset.WAIT(8)
    dw 0x58000000
    Moveset.END()
    bair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(4)
    dw 0x58000064
    Moveset.WAIT(3)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(15,0,0,0,0,0,145,1,1,14,0,0,1,42,0,95,41,0,2)
    Moveset.HITBOX(14,1,0,0,0,0,145,1,1,14,0,0,1,42,0,95,41,0,2)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.WAIT(15)
    dw 0x58000000
    Moveset.END()
    uair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(3)
    dw 0x58000064
    Moveset.WAIT(3)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(12,0,0,0,0,0,139,1,1,12,0,0,1,38,0,92,84,0,1)
    Moveset.HITBOX(11,1,0,0,0,0,139,1,1,12,0,0,1,38,0,92,84,0,1)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.WAIT(11)
    dw 0x58000000
    Moveset.END()
    dair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(6)
    dw 0x58000064
    Moveset.WAIT(4)
    Moveset.SFX(0x002B)
    Moveset.HITBOX(26,0,0,0,0,0,125,1,1,14,0,0,1,24,0,82,270,1,2)
    Moveset.HITBOX(25,1,0,0,0,0,125,1,1,14,0,0,1,24,0,82,270,1,2)
    Moveset.WAIT(3)
    Moveset.HITBOX(26,0,0,0,0,0,114,1,1,8,0,0,1,31,0,69,61,1,1)
    Moveset.HITBOX(25,1,0,0,0,0,114,1,1,8,0,0,1,31,0,69,61,1,1)
    Moveset.WAIT(8)
    Moveset.END_HITBOXES()
    Moveset.WAIT(11)
    dw 0x58000000
    Moveset.END()
    landing_nair:
    Moveset.END_HITBOXES()
    Moveset.END()
    landing_fair:
    Moveset.END_HITBOXES()
    Moveset.END()
    landing_bair:
    Moveset.END_HITBOXES()
    Moveset.END()
    landing_uair:
    Moveset.END_HITBOXES()
    Moveset.END()
    landing_dair:
    Moveset.END_HITBOXES()
    Moveset.END()
}
