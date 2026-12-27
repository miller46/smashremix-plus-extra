// Original closed-fist challenge; preserve measured native60-clock/flag60.
// Quiet gesture; no donor hand swap, attack or status hook.
scope EarthwormJimTaunt {
    OS.align(4)
    taunt:
    Moveset.SLOPE_CONTOUR(3)
    Moveset.AFTER(12)
    Moveset.AFTER(60)
    Moveset.SET_FLAG(1)
    Moveset.END()
}
Character.edit_action_parameters(EARTHWORMJIM,0xBD,File.EARTHWORMJIM_ANIM_TAUNT,EarthwormJimTaunt.taunt,0x1)
