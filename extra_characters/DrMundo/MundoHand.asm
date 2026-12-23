// A hand is an instance DObj. Neither the shared fighter model nor the weapon
// list is edited. The engine clears proc_passive on each change of action.
include "./cleaver_hand.asm"
scope MundoHand {
    scope changed_: {
        addiu sp, sp, -0x20
        sw ra, 0x1C(sp)
        sw a0, 0x18(sp)
        jal DrMundoGrabs.on_action_changed_
        sw a1, 0x14(sp)
        lw t0, 0x18(sp)
        lw a0, 4(t0)
        beqz a0, _out
        lw a1, 0x14(sp)
        jal update_
        nop
        _out:
        lw ra, 0x1C(sp)
        jr ra
        addiu sp, sp, 0x20
    }
    scope tick_: {
        j update_
        or a1, r0, r0
    }
    scope update_: {
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.DRMUNDO
        bne t1, t2, _out
        nop
        lw t1, DrMundoMovesData.HAND_STRUCT_OFFSET(t0)
        beqz t1, _out
        nop
        lw t2, 4(t1)
        bne t2, a0, _out
        nop
        li t2, Character.DRMUNDO_file_4_ptr
        lw t2, 0(t2)
        beqz t2, _out
        li t3, MundoGrip.ARMED
        addu t3, t3, t2
        li t4, MundoGrip.EMPTY
        addu t4, t4, t2
        lw t5, 0x50(t1)
        // A new throw or melee windup draws a fresh blade, even if a
        // preceding projectile is still alive. A miss cannot disarm a player.
        lli t6, DrMundoSpecials.THROW_GROUND
        beq a1, t6, _draw
        lli t6, DrMundoSpecials.THROW_AIR
        beq a1, t6, _draw
        addiu t6, a1, -0xBE
        sltiu t6, t6, 24
        bnez t6, _draw
        nop
        bne t5, t4, _out
        nop
        lw t6, 0x9FC(t0)
        li t7, tick_
        beqz t6, _list
        nop
        bne t6, t7, _draw
        nop
        _list:
        // Even point-blank hits should leave a clearly empty follow-through.
        lw t6, 0x24(t0)
        addiu t6, t6, -DrMundoSpecials.THROW_GROUND
        sltiu t6, t6, 2
        beqz t6, _scan
        nop
        lwc1 f4, 0x78(a0)
        lui t6, 0x41C0
        mtc1 t6, f6
        c.lt.s f4, f6
        nop
        bc1t _keep
        nop
        _scan:
        lui t6, 0x8004
        lw t6, 0x6704(t6)
        lli t8, 32
        _next:
        beqz t6, _draw
        nop
        lw t9, 0x84(t6)
        beqz t9, _skip
        nop
        lw v0, 0x278(t9)
        li v1, DrMundoSpecials.projectile_main_
        bne v0, v1, _skip
        nop
        lw v0, 8(t9)
        bne v0, a0, _skip
        nop
        lw v0, 0x14(t9)
        lw v1, 0x18(t0)
        bne v0, v1, _skip
        nop
        _keep:
        jr ra
        sw t7, 0x9FC(t0)
        _skip:
        addiu t8, t8, -1
        bnez t8, _next
        lw t6, 4(t6)
        _draw:
        bne t5, t4, _stop
        nop
        sw t3, 0x50(t1)
        _stop:
        lw t6, 0x9FC(t0)
        li t7, tick_
        bne t6, t7, _out
        nop
        sw r0, 0x9FC(t0)
        _out:
        jr ra
        nop
    }
    // a0 is the fighter, called only after a successful weapon allocation.
    scope release_: {
        lw t0, 0x84(a0)
        lw t1, DrMundoMovesData.HAND_STRUCT_OFFSET(t0)
        lw t2, 0x9FC(t0)
        bnez t2, _out
        nop
        li t2, Character.DRMUNDO_file_4_ptr
        lw t2, 0(t2)
        li t3, MundoGrip.ARMED
        addu t3, t3, t2
        lw t4, 0x50(t1)
        bne t3, t4, _out
        nop
        li t3, MundoGrip.EMPTY
        addu t3, t3, t2
        sw t3, 0x50(t1)
        li t3, tick_
        sw t3, 0x9FC(t0)
        _out:
        jr ra
        nop
    }
}
Character.table_patch_start(on_action_changed,Character.id.DRMUNDO,4)
dw MundoHand.changed_
OS.patch_end()
