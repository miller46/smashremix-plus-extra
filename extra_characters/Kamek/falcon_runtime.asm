if (CaptainShared.get_kick_anim_struct_.kamek_select_kick & 3) != 0 {
    error "Kamek Falcon kick resource hook is not aligned"
}
if (CaptainShared.get_punch_anim_struct_.kamek_select_punch & 3) != 0 {
    error "Kamek Falcon punch resource hook is not aligned"
}
if (CaptainShared.get_entry_anim_struct_.kamek_select_entry & 3) != 0 {
    error "Kamek Falcon entry resource hook is not aligned"
}
if (CaptainShared.get_entry_file_ptr_.kamek_select_entry_file & 3) != 0 {
    error "Kamek Falcon entry file hook is not aligned"
}
if (CaptainShared.get_punch_bone_.kamek_select_punch_joint & 3) != 0 {
    error "Kamek Falcon punch joint hook is not aligned"
}

scope KamekFalcon {
    // These are native Falcon descriptors, preserving the established Remix
    // size routines. File heads explicitly bind Kamek's loaded slots
    // instead of Captain aliases.
    // Config supplies native Special2 (0x15E) in slot 7 and Special3 (0x14D)
    // in slot 8; Character owns loading/unloading these per-character slots.
    OS.align(4)
    kick_anim_struct:
    dw  0x060F0000
    dw  Character.KAMEK_file_7_ptr
    OS.copy_segment(0xA9ACC, 0x08)
    dw  Size.falcon.kick.update_routine_
    OS.copy_segment(0xA9AD8, 0x14)

    punch_anim_struct:
    dw  0x020F0000
    dw  Character.KAMEK_file_8_ptr
    dw  0x501C0000
    OS.copy_segment(0xA9AF8, 0x08)
    dw  Size.falcon.punch.render_routine_
    OS.copy_segment(0xA9B04, 0x10)

    entry_anim_struct:
    dw  0x060A0000
    dw  Character.KAMEK_file_7_ptr
    OS.copy_segment(0xA9EAC, 0x20)
}
