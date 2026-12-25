// Quiet menu acting; measured NULL screen callbacks stay native.
// Rows6..E and dynamic appearances remain exact. Never write slotF.
scope ZangiefMenuData {
    OS.align(4)
    quiet:
    Moveset.END()
}
Character.edit_menu_action_parameters(ZANGIEF,0,File.ZANGIEF_ANIM_MENU_WAIT,ZangiefMenuData.quiet,0x1)
Character.edit_menu_action_parameters(ZANGIEF,1,File.ZANGIEF_ANIM_MENU_VICTORY_1,ZangiefMenuData.quiet,0x1)
Character.edit_menu_action_parameters(ZANGIEF,2,File.ZANGIEF_ANIM_MENU_VICTORY_2,ZangiefMenuData.quiet,0x1)
Character.edit_menu_action_parameters(ZANGIEF,3,File.ZANGIEF_ANIM_MENU_SELECTED,ZangiefMenuData.quiet,0x1)
Character.edit_menu_action_parameters(ZANGIEF,4,File.ZANGIEF_ANIM_MENU_WAIT,ZangiefMenuData.quiet,0x1)
Character.edit_menu_action_parameters(ZANGIEF,5,File.ZANGIEF_ANIM_MENU_LOSE,ZangiefMenuData.quiet,0x1)
