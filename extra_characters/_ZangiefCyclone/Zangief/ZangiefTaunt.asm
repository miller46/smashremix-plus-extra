// Chest beat and beckon. Keep the native 60-tick flag.
scope ZangiefTaunt {
    OS.align(4)
    taunt:
    Moveset.SLOPE_CONTOUR(3)
    Moveset.AFTER(12)
    Moveset.SFX(0x002B)
    Moveset.AFTER(24)
    Moveset.VOICE(Zangief.FGM.DARE)
    Moveset.AFTER(60)
    Moveset.SET_FLAG(1)
    Moveset.END()
}
Character.edit_action_parameters(ZANGIEF,0xBD,File.ZANGIEF_ANIM_TAUNT,ZangiefTaunt.taunt,0x1)
