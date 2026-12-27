// Quiet menu acting; measured NULL screen callbacks stay native.
// Rows6..E and dynamic appearances remain exact. Never write slotF.
scope EarthwormJimMenuData {
    OS.align(4)
    quiet:
    Moveset.END()
}
Character.edit_menu_action_parameters(EARTHWORMJIM,0,File.EARTHWORMJIM_ANIM_MENU_WAIT,EarthwormJimMenuData.quiet,0x1)
Character.edit_menu_action_parameters(EARTHWORMJIM,1,File.EARTHWORMJIM_ANIM_MENU_VICTORY_1,EarthwormJimMenuData.quiet,0x1)
Character.edit_menu_action_parameters(EARTHWORMJIM,2,File.EARTHWORMJIM_ANIM_MENU_VICTORY_2,EarthwormJimMenuData.quiet,0x1)
Character.edit_menu_action_parameters(EARTHWORMJIM,3,File.EARTHWORMJIM_ANIM_MENU_SELECTED,EarthwormJimMenuData.quiet,0x1)
Character.edit_menu_action_parameters(EARTHWORMJIM,4,File.EARTHWORMJIM_ANIM_MENU_WAIT,EarthwormJimMenuData.quiet,0x1)
Character.edit_menu_action_parameters(EARTHWORMJIM,5,File.EARTHWORMJIM_ANIM_MENU_LOSE,EarthwormJimMenuData.quiet,0x1)
