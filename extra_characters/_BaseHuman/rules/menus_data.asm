// Quiet menu acting; measured NULL screen callbacks stay native.
// Rows6..E and dynamic appearances remain exact. Never write slotF.
scope HumanoidMenuData {
    OS.align(4)
    quiet:
    Moveset.END()
}
Character.edit_menu_action_parameters(HUMANOID,0,File.HUMANOID_ANIM_MENU_WAIT,HumanoidMenuData.quiet,0x1)
Character.edit_menu_action_parameters(HUMANOID,1,File.HUMANOID_ANIM_MENU_VICTORY_1,HumanoidMenuData.quiet,0x1)
Character.edit_menu_action_parameters(HUMANOID,2,File.HUMANOID_ANIM_MENU_VICTORY_2,HumanoidMenuData.quiet,0x1)
Character.edit_menu_action_parameters(HUMANOID,3,File.HUMANOID_ANIM_MENU_SELECTED,HumanoidMenuData.quiet,0x1)
Character.edit_menu_action_parameters(HUMANOID,4,File.HUMANOID_ANIM_MENU_WAIT,HumanoidMenuData.quiet,0x1)
Character.edit_menu_action_parameters(HUMANOID,5,File.HUMANOID_ANIM_MENU_LOSE,HumanoidMenuData.quiet,0x1)
