// Quiet menu acting; measured NULL screen callbacks stay native.
// Rows6..E and dynamic appearances remain exact. Never write slotF.
scope OptimusMenuData {
    OS.align(4)
    quiet:
    Moveset.END()
}
Character.edit_menu_action_parameters(OPTIMUS,0,File.OPTIMUS_ANIM_MENU_WAIT,OptimusMenuData.quiet,0x1)
Character.edit_menu_action_parameters(OPTIMUS,1,File.OPTIMUS_ANIM_MENU_VICTORY_1,OptimusMenuData.quiet,0x1)
Character.edit_menu_action_parameters(OPTIMUS,2,File.OPTIMUS_ANIM_MENU_VICTORY_2,OptimusMenuData.quiet,0x1)
Character.edit_menu_action_parameters(OPTIMUS,3,File.OPTIMUS_ANIM_MENU_SELECTED,OptimusMenuData.quiet,0x1)
Character.edit_menu_action_parameters(OPTIMUS,4,File.OPTIMUS_ANIM_MENU_WAIT,OptimusMenuData.quiet,0x1)
Character.edit_menu_action_parameters(OPTIMUS,5,File.OPTIMUS_ANIM_MENU_LOSE,OptimusMenuData.quiet,0x1)
