scope MisesBook {
    OS.align(4)
    charge_frames:
    db 7,6,5,0
    ChargeSmashAttacks.set_charged_smash_attacks(Character.id.MISES,charge_frames)
    jab_1:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(2)
    Moveset.SFX(0x2B)
    Moveset.WAIT(1)
    Moveset.HITBOX(16,0,0,41,-12,-3,95,1,1,3,0,0,1,15,0,38,75,0,1)
    Moveset.HITBOX(15,1,0,37,0,0,84,1,1,3,0,0,1,15,0,38,75,0,1)
    Moveset.WAIT(4)
    Moveset.END_HITBOXES()
    Moveset.WAIT(2)
    dw 0x58000001
    Moveset.END()

    jab_2:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(4)
    Moveset.SFX(0x2B)
    Moveset.WAIT(1)
    Moveset.HITBOX(10,0,0,-47,-12,10,139,1,1,7,0,0,1,28,0,82,43,0,1)
    Moveset.HITBOX(9,1,0,56,0,0,103,1,1,7,0,0,1,28,0,82,43,0,1)
    Moveset.CREATE_GFX(10,31,0,0,0,4,4,4)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.END()

    dash_attack:
    Moveset.END_HITBOXES()
    Moveset.WAIT(2)
    Moveset.CREATE_GFX(0,18,0,18,-125,16,0,26)
    Moveset.WAIT(3)
    Moveset.SFX(0x43)
    Moveset.WAIT(1)
    Moveset.HITBOX(14,0,0,15,0,0,122,1,1,11,3,0,1,36,0,84,61,0,2)
    Moveset.HITBOX(6,1,0,0,66,0,137,1,1,11,3,0,1,36,0,84,61,0,2)
    Moveset.HITBOX(16,2,0,35,0,0,105,1,1,11,3,0,1,36,0,84,61,0,2)
    Moveset.WAIT(10)
    Moveset.END_HITBOXES()
    Moveset.END()

    utilt:
    Moveset.END_HITBOXES()
    Moveset.WAIT(5)
    Moveset.SFX(0x2B)
    Moveset.WAIT(1)
    Moveset.HITBOX(16,0,0,41,-12,-3,95,1,1,9,0,0,1,29,0,83,92,0,1)
    Moveset.HITBOX(15,1,0,37,0,0,84,1,1,9,0,0,1,29,0,83,92,0,1)
    Moveset.WAIT(8)
    Moveset.END_HITBOXES()
    Moveset.END()

    dtilt:
    Moveset.END_HITBOXES()
    Moveset.WAIT(5)
    Moveset.SFX(0x2B)
    Moveset.WAIT(1)
    Moveset.HITBOX(28,0,0,32,-2,0,103,1,1,8,0,0,1,30,0,71,78,0,1)
    Moveset.HITBOX(26,1,0,96,0,0,94,1,1,8,0,0,1,30,0,71,78,0,1)
    Moveset.HITBOX(0,2,0,0,64,121,89,1,1,8,0,0,1,30,0,71,78,0,1)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.END()

    usmash:
    Moveset.END_HITBOXES()
    Moveset.WAIT(8)
    Moveset.CREATE_GFX(0,18,0,18,0,16,0,26)
    Moveset.WAIT(1)
    Moveset.SFX(MisesSounds.FGM.SLAM)
    Moveset.WAIT(1)
    Moveset.HITBOX(10,0,0,-47,-12,10,139,1,1,17,3,0,1,38,0,103,85,0,2)
    Moveset.HITBOX(9,1,0,56,0,0,103,1,1,17,3,0,1,38,0,103,85,0,2)
    Moveset.CREATE_GFX(10,31,0,0,0,4,4,4)
    Moveset.SCREEN_SHAKE(0)
    Moveset.WAIT(7)
    Moveset.END_HITBOXES()
    Moveset.END()

    dsmash:
    Moveset.END_HITBOXES()
    Moveset.WAIT(8)
    Moveset.SFX(MisesSounds.FGM.SLAM)
    Moveset.WAIT(1)
    Moveset.HITBOX(10,0,0,-47,-12,10,139,1,1,14,3,0,1,40,0,94,37,0,2)
    Moveset.HITBOX(9,1,0,56,0,0,103,1,1,14,3,0,1,40,0,94,37,0,2)
    Moveset.CREATE_GFX(10,31,0,0,0,4,4,4)
    Moveset.SCREEN_SHAKE(0)
    Moveset.CREATE_GFX(0,18,0,18,165,12,0,14)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.WAIT(6)
    Moveset.SFX(MisesSounds.FGM.SLAM)
    Moveset.WAIT(1)
    Moveset.CREATE_GFX(10,31,0,0,0,4,4,4)
    Moveset.CREATE_GFX(0,18,0,18,-165,12,0,14)
    Moveset.HITBOX(10,0,0,-47,-12,10,139,1,1,14,3,0,1,40,0,94,143,0,2)
    Moveset.HITBOX(9,1,0,56,0,0,103,1,1,14,3,0,1,40,0,94,143,0,2)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.END()

    nair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(3)
    dw 0x58000064
    Moveset.WAIT(1)
    Moveset.SFX(0x2B)
    Moveset.WAIT(1)
    Moveset.HITBOX(28,0,0,32,-2,0,103,1,1,9,0,0,1,27,0,80,54,0,1)
    Moveset.HITBOX(26,1,0,96,0,0,94,1,1,9,0,0,1,27,0,80,54,0,1)
    Moveset.HITBOX(23,2,0,32,-2,0,103,1,1,9,0,0,1,27,0,80,54,0,1)
    Moveset.HITBOX(21,3,0,96,0,0,94,1,1,9,0,0,1,27,0,80,54,0,1)
    Moveset.WAIT(21)
    Moveset.END_HITBOXES()
    Moveset.WAIT(7)
    dw 0x58000000
    Moveset.END()

    fair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(3)
    dw 0x58000064
    Moveset.WAIT(5)
    Moveset.SFX(MisesSounds.FGM.SLAM)
    Moveset.WAIT(1)
    Moveset.HITBOX(10,0,0,-47,-12,10,139,1,1,13,3,0,1,33,0,90,39,0,2)
    Moveset.HITBOX(9,1,0,56,0,0,103,1,1,13,3,0,1,33,0,90,39,0,2)
    Moveset.CREATE_GFX(10,31,0,0,0,4,4,4)
    Moveset.WAIT(13)
    Moveset.END_HITBOXES()
    Moveset.WAIT(10)
    dw 0x58000000
    Moveset.END()

    bair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(3)
    dw 0x58000064
    Moveset.WAIT(3)
    Moveset.SFX(0x2B)
    Moveset.WAIT(1)
    Moveset.HITBOX(23,0,0,32,-2,0,103,1,1,12,0,0,1,35,0,93,39,0,1)
    Moveset.HITBOX(21,1,0,96,0,0,94,1,1,12,0,0,1,35,0,93,39,0,1)
    Moveset.WAIT(11)
    Moveset.END_HITBOXES()
    Moveset.WAIT(10)
    dw 0x58000000
    Moveset.END()

    uair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(3)
    dw 0x58000064
    Moveset.WAIT(2)
    Moveset.SFX(0x2B)
    Moveset.WAIT(1)
    Moveset.HITBOX(16,0,0,41,-12,-3,95,1,1,11,0,0,1,33,0,88,83,0,1)
    Moveset.HITBOX(15,1,0,37,0,0,84,1,1,11,0,0,1,33,0,88,83,0,1)
    Moveset.WAIT(14)
    Moveset.END_HITBOXES()
    Moveset.WAIT(10)
    dw 0x58000000
    Moveset.END()

    dair:
    Moveset.END_HITBOXES()
    dw 0x58000000
    Moveset.WAIT(3)
    dw 0x58000064
    Moveset.WAIT(6)
    Moveset.SFX(0x43)
    Moveset.WAIT(1)
    Moveset.HITBOX(28,0,0,29,0,0,106,1,1,14,3,0,1,25,0,86,270,0,2)
    Moveset.HITBOX(23,1,0,29,0,0,106,1,1,14,3,0,1,25,0,86,270,0,2)
    Moveset.HITBOX(26,2,0,85,0,0,92,1,1,14,3,0,1,25,0,86,270,0,2)
    Moveset.WAIT(22)
    Moveset.END_HITBOXES()
    Moveset.WAIT(5)
    dw 0x58000000
    Moveset.END()

    ftilt_high:
    Moveset.END_HITBOXES()
    Moveset.WAIT(4)
    Moveset.SFX(0x2B)
    Moveset.WAIT(1)
    Moveset.HITBOX(10,0,0,-47,-12,10,139,1,1,9,0,0,1,26,0,82,57,0,1)
    Moveset.HITBOX(9,1,0,56,0,0,103,1,1,9,0,0,1,26,0,82,57,0,1)
    Moveset.HITBOX(0,2,0,0,305,145,111,1,1,9,0,0,1,26,0,82,57,0,1)
    Moveset.CREATE_GFX(10,31,0,0,0,4,4,4)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.END()

    fsmash_high:
    Moveset.END_HITBOXES()
    Moveset.WAIT(9)
    Moveset.CREATE_GFX(0,18,0,18,-108,10,0,13)
    Moveset.WAIT(1)
    Moveset.SFX(MisesSounds.FGM.SLAM)
    Moveset.WAIT(1)
    Moveset.HITBOX(10,0,0,-47,-12,10,139,1,1,18,3,0,1,42,0,101,51,0,2)
    Moveset.HITBOX(9,1,0,56,0,0,103,1,1,18,3,0,1,42,0,101,51,0,2)
    Moveset.HITBOX(0,2,0,0,305,145,111,1,1,18,3,0,1,42,0,101,51,0,2)
    Moveset.CREATE_GFX(10,31,0,0,0,4,4,4)
    Moveset.SCREEN_SHAKE(0)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.END()

    ftilt_mid_high:
    Moveset.END_HITBOXES()
    Moveset.WAIT(4)
    Moveset.SFX(0x2B)
    Moveset.WAIT(1)
    Moveset.HITBOX(10,0,0,-47,-12,10,139,1,1,9,0,0,1,26,0,82,49,0,1)
    Moveset.HITBOX(9,1,0,56,0,0,103,1,1,9,0,0,1,26,0,82,49,0,1)
    Moveset.HITBOX(0,2,0,0,305,145,111,1,1,9,0,0,1,26,0,82,49,0,1)
    Moveset.CREATE_GFX(10,31,0,0,0,4,4,4)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.END()

    fsmash_mid_high:
    Moveset.END_HITBOXES()
    Moveset.WAIT(9)
    Moveset.CREATE_GFX(0,18,0,18,-108,10,0,13)
    Moveset.WAIT(1)
    Moveset.SFX(MisesSounds.FGM.SLAM)
    Moveset.WAIT(1)
    Moveset.HITBOX(10,0,0,-47,-12,10,139,1,1,18,3,0,1,42,0,101,45,0,2)
    Moveset.HITBOX(9,1,0,56,0,0,103,1,1,18,3,0,1,42,0,101,45,0,2)
    Moveset.HITBOX(0,2,0,0,305,145,111,1,1,18,3,0,1,42,0,101,45,0,2)
    Moveset.CREATE_GFX(10,31,0,0,0,4,4,4)
    Moveset.SCREEN_SHAKE(0)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.END()

    ftilt:
    Moveset.END_HITBOXES()
    Moveset.WAIT(4)
    Moveset.SFX(0x2B)
    Moveset.WAIT(1)
    Moveset.HITBOX(10,0,0,-47,-12,10,139,1,1,9,0,0,1,26,0,82,42,0,1)
    Moveset.HITBOX(9,1,0,56,0,0,103,1,1,9,0,0,1,26,0,82,42,0,1)
    Moveset.HITBOX(0,2,0,0,305,145,111,1,1,9,0,0,1,26,0,82,42,0,1)
    Moveset.CREATE_GFX(10,31,0,0,0,4,4,4)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.END()

    fsmash:
    Moveset.END_HITBOXES()
    Moveset.WAIT(9)
    Moveset.CREATE_GFX(0,18,0,18,-108,10,0,13)
    Moveset.WAIT(1)
    Moveset.SFX(MisesSounds.FGM.SLAM)
    Moveset.WAIT(1)
    Moveset.HITBOX(10,0,0,-47,-12,10,139,1,1,18,3,0,1,42,0,101,39,0,2)
    Moveset.HITBOX(9,1,0,56,0,0,103,1,1,18,3,0,1,42,0,101,39,0,2)
    Moveset.HITBOX(0,2,0,0,305,145,111,1,1,18,3,0,1,42,0,101,39,0,2)
    Moveset.CREATE_GFX(10,31,0,0,0,4,4,4)
    Moveset.SCREEN_SHAKE(0)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.END()

    ftilt_mid_low:
    Moveset.END_HITBOXES()
    Moveset.WAIT(4)
    Moveset.SFX(0x2B)
    Moveset.WAIT(1)
    Moveset.HITBOX(10,0,0,-47,-12,10,139,1,1,9,0,0,1,26,0,82,34,0,1)
    Moveset.HITBOX(9,1,0,56,0,0,103,1,1,9,0,0,1,26,0,82,34,0,1)
    Moveset.HITBOX(0,2,0,0,305,145,111,1,1,9,0,0,1,26,0,82,34,0,1)
    Moveset.CREATE_GFX(10,31,0,0,0,4,4,4)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.END()

    fsmash_mid_low:
    Moveset.END_HITBOXES()
    Moveset.WAIT(9)
    Moveset.CREATE_GFX(0,18,0,18,-108,10,0,13)
    Moveset.WAIT(1)
    Moveset.SFX(MisesSounds.FGM.SLAM)
    Moveset.WAIT(1)
    Moveset.HITBOX(10,0,0,-47,-12,10,139,1,1,18,3,0,1,42,0,101,33,0,2)
    Moveset.HITBOX(9,1,0,56,0,0,103,1,1,18,3,0,1,42,0,101,33,0,2)
    Moveset.HITBOX(0,2,0,0,305,145,111,1,1,18,3,0,1,42,0,101,33,0,2)
    Moveset.CREATE_GFX(10,31,0,0,0,4,4,4)
    Moveset.SCREEN_SHAKE(0)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.END()

    ftilt_low:
    Moveset.END_HITBOXES()
    Moveset.WAIT(4)
    Moveset.SFX(0x2B)
    Moveset.WAIT(1)
    Moveset.HITBOX(10,0,0,-47,-12,10,139,1,1,9,0,0,1,26,0,82,27,0,1)
    Moveset.HITBOX(9,1,0,56,0,0,103,1,1,9,0,0,1,26,0,82,27,0,1)
    Moveset.HITBOX(0,2,0,0,305,145,111,1,1,9,0,0,1,26,0,82,27,0,1)
    Moveset.CREATE_GFX(10,31,0,0,0,4,4,4)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.END()

    fsmash_low:
    Moveset.END_HITBOXES()
    Moveset.WAIT(9)
    Moveset.CREATE_GFX(0,18,0,18,-108,10,0,13)
    Moveset.WAIT(1)
    Moveset.SFX(MisesSounds.FGM.SLAM)
    Moveset.WAIT(1)
    Moveset.HITBOX(10,0,0,-47,-12,10,139,1,1,18,3,0,1,42,0,101,27,0,2)
    Moveset.HITBOX(9,1,0,56,0,0,103,1,1,18,3,0,1,42,0,101,27,0,2)
    Moveset.HITBOX(0,2,0,0,305,145,111,1,1,18,3,0,1,42,0,101,27,0,2)
    Moveset.CREATE_GFX(10,31,0,0,0,4,4,4)
    Moveset.SCREEN_SHAKE(0)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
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
    Moveset.WAIT(1)
    Moveset.SFX(0x43)
    Moveset.CREATE_GFX(0,18,0,18,0,14,0,21)
    Moveset.END()

    taunt:
    Moveset.END_HITBOXES()
    Moveset.SLOPE_CONTOUR(3)
    Moveset.WAIT(23)
    Moveset.SFX(MisesSounds.FGM.SLAM)
    Moveset.WAIT(18)
    Moveset.SFX(0x2B)
    Moveset.WAIT(19)
    Moveset.SET_FLAG(1)
    Moveset.END()

}
scope MisesAttacks {
    scope inactive_main_: {
        lw t0,0x84(a0)
        lw t1,8(t0)
        lli t2,Character.id.MISES
        bne t1,t2,_end
        nop
        lw t1,4(t0)
        bne t1,a0,_end
        nop
        lw t1,0x24(t0)
        addiu t1,t1,-0xDC
        sltiu t1,t1,4
        beqz t1,_end
        nop
        j 0x800DEE54
        nop
        _end:
        jr ra
        nop
    }
}
Character.table_patch_start(jab_3,Character.id.MISES,4)
dw Character.jab_3.DISABLED
OS.patch_end()
Character.table_patch_start(rapid_jab,Character.id.MISES,4)
dw Character.rapid_jab.DISABLED
OS.patch_end()
Character.edit_action_parameters(MISES,0xDC,File.MISES_ANIM_JAB_2,MisesMovesData.empty_moveset,0x1)
Character.edit_action(MISES,0xDC,0x12,MisesAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(MISES,0xDD,File.MISES_ANIM_JAB_2,MisesMovesData.empty_moveset,0x1)
Character.edit_action(MISES,0xDD,0x12,MisesAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(MISES,0xDE,File.MISES_ANIM_JAB_2,MisesMovesData.empty_moveset,0x1)
Character.edit_action(MISES,0xDE,0x12,MisesAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)
Character.edit_action_parameters(MISES,0xDF,File.MISES_ANIM_JAB_2,MisesMovesData.empty_moveset,0x1)
Character.edit_action(MISES,0xDF,0x12,MisesAttacks.inactive_main_,0,0x800D8C14,0x800DDF44)

Character.edit_action_parameters(MISES,0xBE,File.MISES_ANIM_JAB_1,MisesBook.jab_1,0x1)
Character.edit_action_parameters(MISES,0xBF,File.MISES_ANIM_JAB_2,MisesBook.jab_2,0x1)
Character.edit_action_parameters(MISES,0xC0,File.MISES_ANIM_DASH_ATTACK,MisesBook.dash_attack,0x40000001)
Character.edit_action_parameters(MISES,0xC7,File.MISES_ANIM_UTILT,MisesBook.utilt,0x1)
Character.edit_action_parameters(MISES,0xC9,File.MISES_ANIM_DTILT,MisesBook.dtilt,0x1)
Character.edit_action_parameters(MISES,0xCF,File.MISES_ANIM_USMASH,MisesBook.usmash,0x1)
Character.edit_action_parameters(MISES,0xD0,File.MISES_ANIM_DSMASH,MisesBook.dsmash,0x1)
Character.edit_action_parameters(MISES,0xD1,File.MISES_ANIM_NAIR,MisesBook.nair,0x1)
Character.edit_action_parameters(MISES,0xD2,File.MISES_ANIM_FAIR,MisesBook.fair,0x1)
Character.edit_action_parameters(MISES,0xD3,File.MISES_ANIM_BAIR,MisesBook.bair,0x1)
Character.edit_action_parameters(MISES,0xD4,File.MISES_ANIM_UAIR,MisesBook.uair,0x1)
Character.edit_action_parameters(MISES,0xD5,File.MISES_ANIM_DAIR,MisesBook.dair,0x1)
Character.edit_action_parameters(MISES,0xC1,File.MISES_ANIM_FTILT_HIGH,MisesBook.ftilt_high,0x1)
Character.edit_action_parameters(MISES,0xCA,File.MISES_ANIM_FSMASH_HIGH,MisesBook.fsmash_high,0x1)
Character.edit_action_parameters(MISES,0xC2,File.MISES_ANIM_FTILT_MID_HIGH,MisesBook.ftilt_mid_high,0x1)
Character.edit_action_parameters(MISES,0xCB,File.MISES_ANIM_FSMASH_MID_HIGH,MisesBook.fsmash_mid_high,0x1)
Character.edit_action_parameters(MISES,0xC3,File.MISES_ANIM_FTILT,MisesBook.ftilt,0x1)
Character.edit_action_parameters(MISES,0xCC,File.MISES_ANIM_FSMASH,MisesBook.fsmash,0x1)
Character.edit_action_parameters(MISES,0xC4,File.MISES_ANIM_FTILT_MID_LOW,MisesBook.ftilt_mid_low,0x1)
Character.edit_action_parameters(MISES,0xCD,File.MISES_ANIM_FSMASH_MID_LOW,MisesBook.fsmash_mid_low,0x1)
Character.edit_action_parameters(MISES,0xC5,File.MISES_ANIM_FTILT_LOW,MisesBook.ftilt_low,0x1)
Character.edit_action_parameters(MISES,0xCE,File.MISES_ANIM_FSMASH_LOW,MisesBook.fsmash_low,0x1)
Character.edit_action_parameters(MISES,0xD6,File.MISES_ANIM_LANDING_NAIR,MisesBook.landing_nair,0x1)
Character.edit_action_parameters(MISES,0xD7,File.MISES_ANIM_LANDING_FAIR,MisesBook.landing_fair,0x1)
Character.edit_action_parameters(MISES,0xD8,File.MISES_ANIM_LANDING_BAIR,MisesBook.landing_bair,0x1)
Character.edit_action_parameters(MISES,0xD9,File.MISES_ANIM_LANDING_UAIR,MisesBook.landing_uair,0x1)
Character.edit_action_parameters(MISES,0xDA,File.MISES_ANIM_LANDING_DAIR,MisesBook.landing_dair,0x1)
Character.edit_action_parameters(MISES,0xBD,File.MISES_ANIM_TAUNT,MisesBook.taunt,0x1)
