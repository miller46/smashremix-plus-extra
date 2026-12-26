// Local copies of common action events with fighter voice edits.
scope AchillesReactions {
    OS.align(4)
    actor_jump:
    dw 0x38000054, 0x80000002, 0x98002C00, 0x00000000
    dw 0x00000064, 0x00640064, 0x04000006, 0x84000000
    dw 0x00000000
    actor_tech:
    dw 0xC4000009, 0x9800AC00, 0x00000000, 0x00000000
    dw 0x00000000
    dw 0x38000011, 0x98007C00, 0x00000000, 0x00000000
    dw 0x00000000, 0x74000003, 0x08000018, 0x74000001
    dw 0x00000000
    actor_roll:
    dw 0xC4000007, 0x9800AC00, 0x00000000, 0x00000000
    dw 0x00000000
    dw 0x3800000B, 0x98007C00, 0x00000000, 0x00000000
    dw 0x00000000, 0x74000003, 0x08000014, 0x74000001
    dw 0xC8000007, 0x00000000
    actor_quick:
    dw 0x98007C00, 0x00000000, 0x00000000, 0x00000000
    dw 0x74000003
    dw 0x08000004, 0x0C0380C0, 0x010E0000, 0x00000000
    dw 0x5A464193, 0x00220000, 0x0C8340C0, 0x00F00000
    dw 0x00000000, 0x5A464193, 0x00220000, 0x0D00A0C0
    dw 0x00A00000, 0x00000000, 0x5A464193, 0x00220000
    dw 0x4C00002A, 0x98004C00, 0x0000FFB0, 0xFF4C0000
    dw 0x00000000, 0x04000002, 0x74000001, 0x04000002
    dw 0x18000000, 0x00000000
    actor_slow:
    dw 0x98007C00, 0x00000000, 0x00000000, 0x00000000
    dw 0x74000003
    dw 0x08000009, 0x0C00A080, 0x00960000, 0x00000000
    dw 0x5A464193, 0x00220000, 0x0C814080, 0x01180000
    dw 0x00000000, 0x5A464193, 0x00220000, 0x98004C00
    dw 0x00000000, 0xFF6A0000, 0x00000000, 0x4C00002A
    dw 0x04000002, 0x74000001, 0x04000004, 0x18000000
    dw 0x00000000
    actor_break:
    dw 0x9BF88800, 0x00000000, 0x00000000, 0x00000000
    dw 0x74000003
    actor_break_loop:
    dw 0xAC000006, 0x98007C00, 0x00000000, 0x007800C8
    dw 0x00C800C8, 0x80000003, 0x98002800, 0x00000000
    dw 0x007800C8, 0x00C800C8, 0x04000004, 0x84000000
    Moveset.GO_TO(AchillesReactions.actor_break_loop)
    actor_stunned:
    dw 0xBC000003
    dw 0xAC000006, 0x8000000C, 0x9800A000, 0x00000082
    dw 0x000000C8, 0x010400C8, 0x0400000A, 0x84000000
    Moveset.GO_TO(AchillesReactions.actor_stunned)
    actor_sleep:
    dw 0xAC000006, 0xBC000003, 0x98016800, 0x00000096
    dw 0x000000F0, 0x012C00F0, 0x0400000A
    Moveset.GO_TO(AchillesReactions.actor_sleep)
}
Character.edit_action_parameters(ACHILLES, 0x18, -1, AchillesReactions.actor_jump, -1)
Character.edit_action_parameters(ACHILLES, 0x19, -1, AchillesReactions.actor_jump, -1)
Character.edit_action_parameters(ACHILLES, 0x51, -1, AchillesReactions.actor_tech, -1)
Character.edit_action_parameters(ACHILLES, 0x49, -1, AchillesReactions.actor_roll, -1)
Character.edit_action_parameters(ACHILLES, 0x4A, -1, AchillesReactions.actor_roll, -1)
Character.edit_action_parameters(ACHILLES, 0x5D, -1, AchillesReactions.actor_quick, -1)
Character.edit_action_parameters(ACHILLES, 0x5F, -1, AchillesReactions.actor_slow, -1)
Character.edit_action_parameters(ACHILLES, 0x9E, -1, AchillesReactions.actor_break, -1)
Character.edit_action_parameters(ACHILLES, 0xA4, -1, AchillesReactions.actor_stunned, -1)
Character.edit_action_parameters(ACHILLES, 0xA5, -1, AchillesReactions.actor_sleep, -1)
