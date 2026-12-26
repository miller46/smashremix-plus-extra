// Watch. Both menu rows are silent. The announcer owns selection.
scope CuWatch {
    OS.align(4)
    challenge:
    Moveset.SLOPE_CONTOUR(3)
    Moveset.AFTER(9)
    Moveset.VOICE_2(CuChulainn.FGM.CHALLENGE)
    Moveset.AFTER(60)
    Moveset.SET_FLAG(1)
    Moveset.END()
}
Character.edit_action_parameters(CUCHULAINN, Action.Taunt, File.CUCHULAINN_ANIM_TAUNT, CuWatch.challenge, 0x1)
Character.edit_menu_action_parameters(CUCHULAINN, 0, File.CUCHULAINN_ANIM_IDLE, CuMovesData.empty_moveset, 0x1)
Character.edit_menu_action_parameters(CUCHULAINN, 4, File.CUCHULAINN_ANIM_SELECT, CuMovesData.empty_moveset, 0x1)
// Answer after the results name. A held last frame has no event loop.
scope CuCourt {
    ulster:
    Moveset.AFTER(165)
    Moveset.SFX(CuChulainn.FGM.ULSTER)
    Moveset.END()
    oath:
    Moveset.AFTER(165)
    Moveset.SFX(CuChulainn.FGM.OATH)
    Moveset.END()
    triumph:
    Moveset.AFTER(165)
    Moveset.SFX(CuChulainn.FGM.TRIUMPH)
    Moveset.END()
}
Character.edit_menu_action_parameters(CUCHULAINN, 1, File.CUCHULAINN_ANIM_ULSTER, CuCourt.ulster, 0x1)
Character.edit_menu_action_parameters(CUCHULAINN, 2, File.CUCHULAINN_ANIM_OATH, CuCourt.oath, 0x1)
Character.edit_menu_action_parameters(CUCHULAINN, 3, File.CUCHULAINN_ANIM_TRIUMPH, CuCourt.triumph, 0x1)
Character.edit_menu_action_parameters(CUCHULAINN, 5, File.CUCHULAINN_ANIM_DEFEAT, CuMovesData.empty_moveset, 0x1)
