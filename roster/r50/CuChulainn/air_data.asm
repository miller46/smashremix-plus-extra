// Generated from scripts/cu_chulainn/ulster_air_data.py
scope CuAirData {
    nair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(3)
    dw 0x58000064
    Moveset.SFX(0x2B)
    Moveset.WAIT(1)
    Moveset.HITBOX(23,0,0,0,0,0,127,1,1,10,0,0,1,22,0,79,53,1,1)
    Moveset.HITBOX(28,1,0,0,0,0,126,1,1,10,0,0,1,22,0,79,53,1,1)
    Moveset.HITBOX(4,2,0,0,-148,138,134,1,1,8,0,0,1,22,0,79,63,1,1)
    Moveset.HITBOX(4,3,0,0,-156,-77,130,1,1,8,0,0,1,22,0,79,63,1,1)
    Moveset.WAIT(6)
    dw 0x20038000 // slot 0, late power 7
    dw 0x20838000 // slot 1, late power 7
    dw 0x21028000 // slot 2, late power 5
    dw 0x21828000 // slot 3, late power 5
    Moveset.WAIT(14)
    Moveset.END_HITBOXES()
    Moveset.WAIT(3)
    dw 0x58000000
    Moveset.END()
    fair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(4)
    dw 0x58000064
    Moveset.SFX(0x2B)
    Moveset.WAIT(3)
    Moveset.HITBOX(16,0,0,-412,10,-70,112,1,1,13,0,0,1,24,0,88,41,5,2)
    Moveset.HITBOX(16,1,0,-257,3,-43,117,1,1,9,0,0,1,24,0,88,48,5,1)
    Moveset.HITBOX(16,2,0,-57,-4,-10,135,1,1,9,0,0,1,24,0,88,48,5,1)
    Moveset.HITBOX(16,3,0,166,-11,28,136,1,1,9,0,0,1,24,0,88,48,5,1)
    Moveset.WAIT(6)
    dw 0x20048000 // slot 0, late power 9
    dw 0x20830000 // slot 1, late power 6
    dw 0x21030000 // slot 2, late power 6
    dw 0x21830000 // slot 3, late power 6
    Moveset.WAIT(10)
    Moveset.END_HITBOXES()
    Moveset.WAIT(6)
    dw 0x58000000
    Moveset.END()
    bair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(4)
    dw 0x58000064
    Moveset.SFX(0x2B)
    Moveset.WAIT(2)
    Moveset.HITBOX(9,0,0,31,-59,16,139,1,1,14,0,0,1,30,0,91,36,0,2)
    Moveset.HITBOX(4,1,0,0,-16,-126,134,1,1,10,0,0,1,30,0,91,43,0,1)
    Moveset.WAIT(6)
    dw 0x20050000 // slot 0, late power 10
    dw 0x20838000 // slot 1, late power 7
    Moveset.WAIT(9)
    Moveset.END_HITBOXES()
    Moveset.WAIT(5)
    dw 0x58000000
    Moveset.END()
    uair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(3)
    dw 0x58000064
    Moveset.SFX(0x2B)
    Moveset.WAIT(2)
    Moveset.HITBOX(16,0,0,-412,10,-70,112,1,1,11,0,0,1,23,0,86,86,5,2)
    Moveset.HITBOX(16,1,0,-257,3,-43,117,1,1,8,0,0,1,23,0,86,82,5,1)
    Moveset.HITBOX(16,2,0,-57,-4,-10,135,1,1,8,0,0,1,23,0,86,82,5,1)
    Moveset.HITBOX(16,3,0,122,-11,20,136,1,1,8,0,0,1,23,0,86,82,5,1)
    Moveset.WAIT(6)
    dw 0x20040000 // slot 0, late power 8
    dw 0x20830000 // slot 1, late power 6
    dw 0x21030000 // slot 2, late power 6
    dw 0x21830000 // slot 3, late power 6
    Moveset.WAIT(10)
    Moveset.END_HITBOXES()
    Moveset.WAIT(4)
    dw 0x58000000
    Moveset.END()
    dair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(6)
    dw 0x58000064
    Moveset.SFX(0x2B)
    Moveset.WAIT(4)
    Moveset.CREATE_GFX(16,31,-412,10,-70,14,14,14)
    Moveset.HITBOX(16,0,0,-412,10,-70,112,1,1,15,0,0,1,22,0,80,270,5,2)
    Moveset.HITBOX(16,1,0,-257,3,-43,117,1,1,15,0,0,1,22,0,80,270,5,2)
    Moveset.HITBOX(16,2,0,-57,-4,-10,135,1,1,10,0,0,1,22,0,80,66,5,1)
    Moveset.HITBOX(16,3,0,122,-11,20,136,1,1,10,0,0,1,22,0,80,66,5,1)
    Moveset.WAIT(8)
    dw 0x20050000 // slot 0, late power 10
    dw 0x20850000 // slot 1, late power 10
    dw 0x21038000 // slot 2, late power 7
    dw 0x21838000 // slot 3, late power 7
    Moveset.WAIT(16)
    Moveset.END_HITBOXES()
    Moveset.WAIT(6)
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
