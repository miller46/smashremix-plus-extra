// Acknowledgement. The right thumb is visible through the nod.
scope OptimusTaunt {
    OS.align(4)
    taunt:
    Moveset.SLOPE_CONTOUR(3)
    Moveset.AFTER(12)
    Moveset.VOICE_2(Optimus.FGM.KIND)
    Moveset.AFTER(60)
    Moveset.SET_FLAG(1)
    Moveset.END()
}
Character.edit_action_parameters(OPTIMUS,0xBD,File.OPTIMUS_ANIM_TAUNT,OptimusTaunt.taunt,0x1)
