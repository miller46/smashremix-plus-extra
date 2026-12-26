// Quiet menu acting; measured NULL screen callbacks stay native.
// Rows6..E and dynamic appearances remain exact. Never write slotF.
scope CoreMenuData {
    OS.align(4)
    quiet:
    Moveset.END()
}
Character.edit_menu_action_parameters(CORE,0,File.CORE_ANIM_MENU_WAIT,CoreMenuData.quiet,0x1)
Character.edit_menu_action_parameters(CORE,1,File.CORE_ANIM_MENU_VICTORY_1,CoreMenuData.quiet,0x1)
Character.edit_menu_action_parameters(CORE,2,File.CORE_ANIM_MENU_VICTORY_2,CoreMenuData.quiet,0x1)
Character.edit_menu_action_parameters(CORE,3,File.CORE_ANIM_MENU_SELECTED,CoreMenuData.quiet,0x1)
Character.edit_menu_action_parameters(CORE,4,File.CORE_ANIM_MENU_WAIT,CoreMenuData.quiet,0x1)
Character.edit_menu_action_parameters(CORE,5,File.CORE_ANIM_MENU_LOSE,CoreMenuData.quiet,0x1)
