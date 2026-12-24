scope KamekTaunt {
    taunt:
    Moveset.AFTER(25)
    Moveset.CREATE_GFX(16,0x7B,-206,-92,6,4,4,4)
    Moveset.SFX(KamekSounds.FGM.GLYPH)
    Moveset.AFTER(60)
    Moveset.SET_FLAG(1)
    Moveset.END()
}
Character.edit_action_parameters(KAMEK,0xBD,File.KAMEK_ANIM_TAUNT,KamekTaunt.taunt,0x00000001)
