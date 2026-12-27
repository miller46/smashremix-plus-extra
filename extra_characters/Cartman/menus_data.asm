// Quiet menu acting; measured NULL screen callbacks stay native.
// Rows6..E and dynamic appearances remain exact. Never write slotF.
scope CartmanMenuData {
    OS.align(4)
    quiet:
    Moveset.END()
}
Character.edit_menu_action_parameters(CARTMAN,0,File.CARTMAN_ANIM_MENU_WAIT,CartmanMenuData.quiet,0x1)
Character.edit_menu_action_parameters(CARTMAN,1,File.CARTMAN_ANIM_MENU_VICTORY_1,CartmanMenuData.quiet,0x1)
Character.edit_menu_action_parameters(CARTMAN,2,File.CARTMAN_ANIM_MENU_VICTORY_2,CartmanMenuData.quiet,0x1)
Character.edit_menu_action_parameters(CARTMAN,3,File.CARTMAN_ANIM_MENU_SELECTED,CartmanMenuData.quiet,0x1)
Character.edit_menu_action_parameters(CARTMAN,4,File.CARTMAN_ANIM_MENU_SELECTED,CartmanMenuData.quiet,0x1)
Character.edit_menu_action_parameters(CARTMAN,5,File.CARTMAN_ANIM_MENU_LOSE,CartmanMenuData.quiet,0x1)
