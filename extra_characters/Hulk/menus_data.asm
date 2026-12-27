// Quiet menu acting; measured NULL screen callbacks stay native.
// Rows6..E and dynamic appearances remain exact. Never write slotF.
scope HulkMenuData {
    OS.align(4)
    quiet:
    Moveset.END()
}
Character.edit_menu_action_parameters(HULK,0,File.HULK_ANIM_MENU_WAIT,HulkMenuData.quiet,0x1)
Character.edit_menu_action_parameters(HULK,1,File.HULK_ANIM_MENU_VICTORY_1,HulkMenuData.quiet,0x1)
Character.edit_menu_action_parameters(HULK,2,File.HULK_ANIM_MENU_VICTORY_2,HulkMenuData.quiet,0x1)
Character.edit_menu_action_parameters(HULK,3,File.HULK_ANIM_MENU_SELECTED,HulkMenuData.quiet,0x1)
Character.edit_menu_action_parameters(HULK,4,File.HULK_ANIM_MENU_SELECTED,HulkMenuData.quiet,0x1)
Character.edit_menu_action_parameters(HULK,5,File.HULK_ANIM_MENU_LOSE,HulkMenuData.quiet,0x1)
