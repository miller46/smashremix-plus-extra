// Quiet menu acting; measured NULL screen callbacks stay native.
// Rows6..E and dynamic appearances remain exact. Never write slotF.
scope TallMenuData {
    OS.align(4)
    quiet:
    Moveset.END()
}
Character.edit_menu_action_parameters(TALL,0,File.TALL_ANIM_MENU_WAIT,TallMenuData.quiet,0x1)
Character.edit_menu_action_parameters(TALL,1,File.TALL_ANIM_MENU_VICTORY_1,TallMenuData.quiet,0x1)
Character.edit_menu_action_parameters(TALL,2,File.TALL_ANIM_MENU_VICTORY_2,TallMenuData.quiet,0x1)
Character.edit_menu_action_parameters(TALL,3,File.TALL_ANIM_MENU_SELECTED,TallMenuData.quiet,0x1)
Character.edit_menu_action_parameters(TALL,4,File.TALL_ANIM_MENU_WAIT,TallMenuData.quiet,0x1)
Character.edit_menu_action_parameters(TALL,5,File.TALL_ANIM_MENU_LOSE,TallMenuData.quiet,0x1)
