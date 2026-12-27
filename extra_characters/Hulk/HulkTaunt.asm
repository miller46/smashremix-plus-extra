// Original closed-fist challenge; preserve measured native60-clock/flag60.
// Chest beat and bellow; no donor hand swap, attack or status hook.
scope HulkTaunt {
    OS.align(4)
    taunt:
    Moveset.SLOPE_CONTOUR(3)
    Moveset.AFTER(23)
    Moveset.VOICE_2(Hulk.FGM.ROAR)
    Moveset.AFTER(60)
    Moveset.SET_FLAG(1)
    Moveset.END()
}
Character.edit_action_parameters(HULK,0xBD,File.HULK_ANIM_TAUNT,HulkTaunt.taunt,0x1)
