// Original closed-fist challenge; preserve measured native60-clock/flag60.
// Orders P2 around; no donor hand swap, attack or status hook.
scope CartmanTaunt {
    OS.align(4)
    taunt:
    Moveset.SLOPE_CONTOUR(3)
    Moveset.AFTER(2)
    Moveset.VOICE_2(Cartman.FGM.AUTHORITY)
    Moveset.AFTER(60)
    Moveset.SET_FLAG(1)
    Moveset.END()
}
Character.edit_action_parameters(CARTMAN,0xBD,File.CARTMAN_ANIM_TAUNT,CartmanTaunt.taunt,0x1)
