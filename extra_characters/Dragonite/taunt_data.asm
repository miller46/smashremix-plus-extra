scope DragoniteTaunt {
    taunt:
    Moveset.AFTER(25)
    Moveset.CREATE_GFX(12,0x7B,0,0,0,4,4,4)
    Moveset.SFX(DragoniteSounds.FGM.RAGE)
    Moveset.AFTER(60)
    Moveset.SET_FLAG(1)
    Moveset.END()
}
Character.edit_action_parameters(DRAGONITE,0xBD,File.DRAGONITE_ANIM_TAUNT,DragoniteTaunt.taunt,0x00000001)
