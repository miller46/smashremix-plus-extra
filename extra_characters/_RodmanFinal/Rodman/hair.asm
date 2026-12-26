// Both detail levels share these relative offsets from this player's neck DL.
// A held ball uses the opposite wrist. Never write a palette shared by ports.
scope RodmanHair {
    OS.align(4)
    deltas:
    dw 3712,77232,85488,93744,102000,110256
    scope update_: {
        beqz a0,_return
        nop
        lw t0,8(a0)
        lli t1,Character.id.RODMAN
        bne t0,t1,_return
        nop
        lw t0,0x914(a0)
        beqz t0,_return
        nop
        lw t1,0x918(a0)
        beqz t1,_return
        nop
        lw t0,0x50(t0)
        beqz t0,_return
        nop
        lw t2,0x50(t1)
        subu t2,t2,t0
        li t3,deltas
        lli t4,6
        _find:
        lw t5,0(t3)
        beq t5,t2,_own
        nop
        addiu t4,t4,-1
        bnez t4,_find
        addiu t3,t3,4
        b _return
        nop
        _own:
        lbu t2,0x10(a0)
        sltiu t3,t2,6
        bnez t3,_valid
        nop
        or t2,r0,r0
        _valid:
        sll t2,t2,2
        li t3,deltas
        addu t3,t3,t2
        lw t3,0(t3)
        addu t0,t0,t3
        sw t0,0x50(t1)
        _return:
        jr ra
        nop
    }
    scope render_update_: {
        addiu sp,sp,-0x30
        sw ra,0x00(sp)
        sw a0,0x04(sp)
        sw t0,0x08(sp)
        sw t1,0x0C(sp)
        sw t2,0x10(sp)
        sw t3,0x14(sp)
        sw t4,0x18(sp)
        sw t5,0x1C(sp)
        sw at,0x20(sp)
        jal update_
        or a0,s8,r0
        lw ra,0x00(sp)
        lw a0,0x04(sp)
        lw t0,0x08(sp)
        lw t1,0x0C(sp)
        lw t2,0x10(sp)
        lw t3,0x14(sp)
        lw t4,0x18(sp)
        lw t5,0x1C(sp)
        lw at,0x20(sp)
        j CharEnvColor.override_env_color_._return
        addiu sp,sp,0x30
    }
}
Character.set_default_costumes(Character.id.RODMAN, 0, 1, 2, 3, 1, 2, 0)
Teams.add_team_costume(YELLOW, RODMAN, 3)
Character.set_costume_shield_colors(RODMAN, GREEN, RED, BLUE, YELLOW, PINK, WHITE, GREEN, GREEN)
