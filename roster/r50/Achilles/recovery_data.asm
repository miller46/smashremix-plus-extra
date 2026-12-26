// Own physical rising spear and native common catch/throw events.
scope AchillesRecoveryData {
    empty:
    Moveset.END()
    usp_ground:
    Moveset.END_HITBOXES()
    Moveset.WAIT(3)
    Moveset.SFX(0x2B)
    Moveset.WAIT(1)
    Moveset.CREATE_GFX(10,31,9,-64,0,4,4,4)
    Moveset.HITBOX(10,0,0,9,-32,0,155,1,1,4,0,0,1,0,54,100,82,0,2)
    Moveset.WAIT(1)
    Moveset.CREATE_GFX(0,18,0,20,-105,20,0,25)
    Moveset.WAIT(2)
    Moveset.END_HITBOXES()
    Moveset.SFX(0x43)
    Moveset.WAIT(1)
    Moveset.CREATE_GFX(16,31,0,-436,0,4,4,4)
    Moveset.HITBOX(16,0,0,0,-413,0,66,1,1,13,0,0,1,44,0,96,79,5,2)
    Moveset.HITBOX(16,1,0,0,-252,0,123,1,1,9,0,0,1,38,0,84,83,5,2)
    Moveset.HITBOX(16,2,0,0,-26,0,123,1,1,9,0,0,1,38,0,84,83,5,2)
    Moveset.HITBOX(16,3,0,0,201,0,123,1,1,9,0,0,1,38,0,84,83,5,2)
    Moveset.WAIT(4)
    Moveset.CREATE_GFX(16,31,0,-436,0,4,4,4)
    Moveset.WAIT(3)
    Moveset.END_HITBOXES()
    Moveset.END()
    usp_air:
    Moveset.END_HITBOXES()
    Moveset.WAIT(3)
    Moveset.SFX(0x2B)
    Moveset.WAIT(1)
    Moveset.CREATE_GFX(10,31,9,-64,0,4,4,4)
    Moveset.HITBOX(10,0,0,9,-32,0,155,1,1,4,0,0,1,0,54,100,82,0,2)
    Moveset.WAIT(3)
    Moveset.END_HITBOXES()
    Moveset.SFX(0x43)
    Moveset.WAIT(1)
    Moveset.CREATE_GFX(16,31,0,-436,0,4,4,4)
    Moveset.HITBOX(16,0,0,0,-413,0,66,1,1,13,0,0,1,44,0,96,79,5,2)
    Moveset.HITBOX(16,1,0,0,-252,0,123,1,1,9,0,0,1,38,0,84,83,5,2)
    Moveset.HITBOX(16,2,0,0,-26,0,123,1,1,9,0,0,1,38,0,84,83,5,2)
    Moveset.HITBOX(16,3,0,0,201,0,123,1,1,9,0,0,1,38,0,84,83,5,2)
    Moveset.WAIT(4)
    Moveset.CREATE_GFX(16,31,0,-436,0,4,4,4)
    Moveset.WAIT(3)
    Moveset.END_HITBOXES()
    Moveset.END()
    fall_special:
    Moveset.END_HITBOXES()
    Moveset.END()
    landing_special:
    Moveset.END_HITBOXES()
    Moveset.END()
    grab:
    Moveset.END_HITBOXES()
    Moveset.THROW_DATA(abort_descriptor)
    Moveset.WAIT(3)
    Moveset.SFX(0x44)
    Moveset.WAIT(1)
    Moveset.HITBOX(10,0,0,9,-32,0,155,1,1,0,0,0,0,0,0,100,281,0,1)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.END()
    grab_pull:
    Moveset.END_HITBOXES()
    Moveset.THROW_DATA(abort_descriptor)
    Moveset.WAIT(3)
    Moveset.SFX(0x2B)
    Moveset.CREATE_GFX(10,31,9,-64,0,4,4,4)
    Moveset.END()
    grab_wait:
    Moveset.END_HITBOXES()
    Moveset.THROW_DATA(abort_descriptor)
    Moveset.END()
    throw_f:
    Moveset.END_HITBOXES()
    Moveset.THROW_DATA(throw_f_descriptor)
    Moveset.WAIT(4)
    Moveset.SFX(0x44)
    Moveset.WAIT(5)
    Moveset.SFX(0x2B)
    Moveset.CREATE_GFX(10,31,9,-64,0,4,4,4)
    dw 0x5C000001
    Moveset.END()
    throw_b:
    Moveset.END_HITBOXES()
    Moveset.THROW_DATA(throw_b_descriptor)
    Moveset.WAIT(4)
    Moveset.SFX(0x44)
    Moveset.WAIT(8)
    Moveset.SFX(0x2B)
    Moveset.CREATE_GFX(10,31,9,-64,0,4,4,4)
    dw 0x5C000002
    Moveset.END()
    abort_descriptor:
    dw -1,0,361,0,0,20,0
    dw -1,0,361,0,0,20,0
    throw_f_descriptor:
    dw 0x34,11,30,83,0,52,0
    dw -1,0,361,0,0,20,0
    throw_b_descriptor:
    dw 0x34,14,54,98,0,53,0
    dw -1,0,361,0,0,20,0
}
