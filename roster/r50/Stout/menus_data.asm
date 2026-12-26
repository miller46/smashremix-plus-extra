// Quiet menu acting; measured NULL screen callbacks stay native.
// Rows6..E and dynamic appearances remain exact. Never write slotF.
scope StoutMenuData {
    OS.align(4)
    quiet:
    Moveset.END()
}
Character.edit_menu_action_parameters(STOUT,0,File.STOUT_ANIM_MENU_WAIT,StoutMenuData.quiet,0x1)
Character.edit_menu_action_parameters(STOUT,1,File.STOUT_ANIM_MENU_VICTORY_1,StoutMenuData.quiet,0x1)
Character.edit_menu_action_parameters(STOUT,2,File.STOUT_ANIM_MENU_VICTORY_2,StoutMenuData.quiet,0x1)
Character.edit_menu_action_parameters(STOUT,3,File.STOUT_ANIM_MENU_SELECTED,StoutMenuData.quiet,0x1)
Character.edit_menu_action_parameters(STOUT,4,File.STOUT_ANIM_MENU_WAIT,StoutMenuData.quiet,0x1)
Character.edit_menu_action_parameters(STOUT,5,File.STOUT_ANIM_MENU_LOSE,StoutMenuData.quiet,0x1)
