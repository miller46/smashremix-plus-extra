scope DragoniteMenuData {
    OS.align(4)
    quiet:
    Moveset.END()
}
Character.edit_menu_action_parameters(DRAGONITE,0,File.DRAGONITE_ANIM_IDLE,DragoniteMenuData.quiet,0x1)
Character.edit_menu_action_parameters(DRAGONITE,1,File.DRAGONITE_ANIM_MENU_VICTORY_1,DragoniteMenuData.quiet,0x1)
Character.edit_menu_action_parameters(DRAGONITE,2,File.DRAGONITE_ANIM_MENU_VICTORY_2,DragoniteMenuData.quiet,0x1)
Character.edit_menu_action_parameters(DRAGONITE,3,File.DRAGONITE_ANIM_MENU_SELECTED,DragoniteMenuData.quiet,0x1)
Character.edit_menu_action_parameters(DRAGONITE,4,File.DRAGONITE_ANIM_MENU_SELECTED,DragoniteMenuData.quiet,0x1)
Character.edit_menu_action_parameters(DRAGONITE,5,File.DRAGONITE_ANIM_MENU_LOSE,DragoniteMenuData.quiet,0x1)

Character.table_patch_start(menu_zoom, Character.id.DRAGONITE, 4)
float32 0.434
OS.patch_end()
