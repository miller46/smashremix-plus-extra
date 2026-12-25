scope GyaradosMenuData {
    OS.align(4)
    quiet:
    Moveset.END()
}
Character.edit_menu_action_parameters(GYARADOS,0,File.GYARADOS_ANIM_IDLE,GyaradosMenuData.quiet,0x1)
Character.edit_menu_action_parameters(GYARADOS,1,File.GYARADOS_ANIM_MENU_VICTORY_1,GyaradosMenuData.quiet,0x1)
Character.edit_menu_action_parameters(GYARADOS,2,File.GYARADOS_ANIM_MENU_VICTORY_2,GyaradosMenuData.quiet,0x1)
Character.edit_menu_action_parameters(GYARADOS,3,File.GYARADOS_ANIM_MENU_SELECTED,GyaradosMenuData.quiet,0x1)
Character.edit_menu_action_parameters(GYARADOS,4,File.GYARADOS_ANIM_MENU_SELECTED,GyaradosMenuData.quiet,0x1)
Character.edit_menu_action_parameters(GYARADOS,5,File.GYARADOS_ANIM_MENU_LOSE,GyaradosMenuData.quiet,0x1)

Character.table_patch_start(menu_zoom, Character.id.GYARADOS, 4)
float32 0.434
OS.patch_end()
