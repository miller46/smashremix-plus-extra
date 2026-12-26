// Achilles A07. Entry uses the saved spawn and LR without a vehicle.
scope AchillesIdentity {
    scope begin_: {
        lw t0, 0x0084(s1)
        bne t0, s0, _continue
        nop
        lw t0, 0x0004(s0)
        bne t0, s1, _continue
        nop
        lw t0, 0x0008(s0)
        ori t1, r0, Character.id.ACHILLES
        bne t0, t1, _continue
        nop
        lw t0, 0x0B1C(s0)
        ori t1, r0, 1
        beq t0, t1, _own
        addiu t2, r0, -1
        bne t0, t2, _continue
        nop
    _own:
        sw t0, 0x0044(s0)
        sw r0, 0x0B24(s0)
    _continue:
        j 0x8013DD68
        nop
    }
    OS.align(4)
    quiet:
    Moveset.END()
    entry_start:
    Moveset.AFTER(1)
    Moveset.SET_FLAG(2)
    Moveset.AFTER(19)
    Moveset.SFX(0x2B)
    Moveset.CREATE_GFX(0,18,0,18,94,20,0,32)
    Moveset.AFTER(25)
    Moveset.CREATE_GFX(0,18,0,18,-106,16,0,30)
    Moveset.END()
    entry_end:
    Moveset.AFTER(5)
    Moveset.SFX(0x44)
    Moveset.END()
    taunt:
    Moveset.AFTER(12)
    Moveset.SFX(0x5BB)
    Moveset.CREATE_GFX(10,31,-134,-31,6,3,3,3)
    Moveset.AFTER(22)
    Moveset.SFX(0x5BB)
    Moveset.CREATE_GFX(10,31,-134,-31,6,3,3,3)
    Moveset.AFTER(38)
    Moveset.SFX(0x43)
    Moveset.AFTER(40)
    Moveset.SFX(0x5BB)
    Moveset.CREATE_GFX(10,31,-132,-31,24,3,3,3)
    Moveset.AFTER(51)
    Moveset.SFX(0x44)
    Moveset.END()
}
Character.edit_action_parameters(ACHILLES, Action.Idle, File.ACHILLES_ANIM_IDLE, AchillesIdentity.quiet, 0)
Character.edit_action_parameters(ACHILLES, Action.Taunt, File.ACHILLES_ANIM_TAUNT, AchillesIdentity.taunt, 0)
Character.edit_action_parameters(ACHILLES, 0xE0, File.ACHILLES_ANIM_ENTRY_START, AchillesIdentity.entry_start, 0x40000001)
Character.edit_action_parameters(ACHILLES, 0xE1, File.ACHILLES_ANIM_ENTRY_START, AchillesIdentity.entry_start, 0x40000001)
Character.edit_action_parameters(ACHILLES, 0xE2, File.ACHILLES_ANIM_ENTRY_END, AchillesIdentity.entry_end, 0x40000001)
Character.edit_action_parameters(ACHILLES, 0xE3, File.ACHILLES_ANIM_ENTRY_END, AchillesIdentity.entry_end, 0x40000001)
Character.table_patch_start(entry_script, Character.id.ACHILLES, 0x4)
dw AchillesIdentity.begin_
OS.patch_end()
Character.edit_menu_action_parameters(ACHILLES, 1, File.ACHILLES_ANIM_WIN_1, AchillesIdentity.quiet, 1)
Character.edit_menu_action_parameters(ACHILLES, 2, File.ACHILLES_ANIM_WIN_2, AchillesIdentity.quiet, 1)
Character.edit_menu_action_parameters(ACHILLES, 3, File.ACHILLES_ANIM_WIN_3, AchillesIdentity.quiet, 1)
Character.edit_menu_action_parameters(ACHILLES, 0, File.ACHILLES_ANIM_IDLE, AchillesIdentity.quiet, 1)
Character.edit_menu_action_parameters(ACHILLES, 4, File.ACHILLES_ANIM_SELECTED, AchillesIdentity.quiet, 1)
Character.edit_menu_action_parameters(ACHILLES, 5, File.ACHILLES_ANIM_LOSS, AchillesIdentity.quiet, 1)
Character.edit_menu_action_parameters(ACHILLES, 13, File.ACHILLES_ANIM_SELECTED, AchillesIdentity.quiet, 1)
Character.edit_menu_action_parameters(ACHILLES, 14, File.ACHILLES_ANIM_SELECTED, AchillesIdentity.quiet, 1)
