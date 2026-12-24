// Burning Agony. One physical attack and one animated display per player.
// The WP owns its timers. No stored fighter pointers, fighter callback changes
// or shared timers, even when both players ignite on the same tick.
include "./burn_data.asm"
scope MundoFire {
    constant LIFE(0x268)
    constant COST(0x29C) // self only, 1% at ignition then every 20 ticks
    constant PHASE(0x2A0)
    OS.align(16)
    projectile:
    dw 0, 0x15, MundoFireArt.file_ptr, 0, 0x1C000000
    dw update_, 0, keep_, keep_, keep_, keep_, keep_, keep_, 0, 0, 0
    scope keep_: {
        jr ra
        or v0, r0, r0
    }

    // Resolve a living owner through the current fighter list first. Returns
    // its FP only while both the port and fighter generation still match.
    scope owner_: {
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lui t2, 0x8004
        lw t2, 0x66FC(t2)
        lli t3, 16
        _test:
        beqz t2, _no
        nop
        beq t1, t2, _found
        nop
        addiu t3, t3, -1
        bnez t3, _test
        lw t2, 4(t2)
        _no:
        jr ra
        or v0, r0, r0
        _found:
        lw v0, 0x84(t2)
        beqz v0, _no
        nop
        lw t3, 4(v0)
        bne t3, t2, _no
        nop
        lw t3, 8(v0)
        lli t4, Character.id.DRMUNDO
        bne t3, t4, _no
        nop
        lw t3, 0x18(v0)
        lw t4, 0x14(t0)
        bne t3, t4, _no
        nop
        lbu t3, 0xD(v0)
        lbu t4, 0x11(t0)
        bne t3, t4, _no
        nop
        jr ra
        nop
    }

    scope toggle_: {
        addiu sp, sp, -0x40
        sw ra, 0x3C(sp)
        sw s1, 0x38(sp)
        sw a0, 0x34(sp)
        lw s1, 0x84(a0)
        lui t0, 0x8004
        lw t0, 0x6704(t0)
        lli t1, 32
        _test:
        beqz t0, _light
        nop
        lw t2, 0x84(t0)
        beqz t2, _skip
        nop
        lw t3, 0x278(t2)
        li t4, update_
        bne t3, t4, _skip
        nop
        lw t3, 8(t2)
        bne t3, a0, _skip
        nop
        lw t3, 0x14(t2)
        lw t4, 0x18(s1)
        bne t3, t4, _skip
        nop
        sw r0, 0x100(t2)
        b _out
        sw r0, LIFE(t2)
        _skip:
        addiu t1, t1, -1
        bnez t1, _test
        lw t0, 4(t0)
        b _out
        nop
        _light:
        lw t0, 0x74(a0)
        addiu a1, sp, 0x20
        jal belt_
        or a0, t0, r0
        lw a0, 0x34(sp)
        li a1, projectile
        addiu a2, sp, 0x20
        jal 0x801655C8
        or a3, r0, r0
        beqz v0, _out
        nop
        lw t0, 0x84(v0)
        lli t1, 180
        sw t1, LIFE(t0)
        lli t1, 20
        sw t1, COST(t0)
        sw r0, PHASE(t0)
        sw r0, 0x20(t0)
        sw r0, 0x24(t0)
        sw r0, 0x28(t0)
        lli t1, 1
        sb t1, 0x144(t0) // fighter interactions only
        or a0, s1, r0
        jal Character.add_percent_
        lli a1, 1
        jal FGM.play_
        lli a0, FGM.hit.FIRE_L
        _out:
        lw s1, 0x38(sp)
        lw ra, 0x3C(sp)
        jr ra
        addiu sp, sp, 0x40
    }

    // TopN world translation plus fixed belt height, unaffected by facing.
    scope belt_: {
        lw t0, 0x1C(a0)
        sw t0, 0(a1)
        lwc1 f4, 0x20(a0)
        lui t1, 0x439C // 312
        mtc1 t1, f6
        add.s f4, f4, f6
        swc1 f4, 4(a1)
        lw t0, 0x24(a0)
        jr ra
        sw t0, 8(a1)
    }

    scope update_: {
        addiu sp, sp, -0x28
        sw ra, 0x24(sp)
        jal owner_
        sw a0, 0x20(sp)
        beqz v0, _die
        nop
        lw t1, 0x24(v0)
        addiu t2, t1, -0xA
        sltiu t2, t2, 27       // move, turn, jump, crouch, land, teeter
        bnez t2, _live
        addiu t2, t1, -0xBE
        sltiu t2, t2, 30       // normal ground/air attacks and landings
        bnez t2, _live
        addiu t2, t1, -0xE4
        sltiu t2, t2, 4        // throw and toggle. No shield, grab, hurt or Up B.
        beqz t2, _die
        nop
        _live:
        lw a0, 0x20(sp)
        lw t0, 0x84(a0)
        lw t1, LIFE(t0)
        addiu t1, t1, -1
        blez t1, _die
        sw t1, LIFE(t0)
        lw t1, COST(t0)
        addiu t1, t1, -1
        bnez t1, _move
        sw t1, COST(t0)
        lli t1, 20
        sw t1, COST(t0)
        or a0, v0, r0
        jal Character.add_percent_
        lli a1, 1
        _move:
        lw t0, 0x20(sp)
        lw t1, 0x84(t0)
        lw t2, 8(t1)
        lw a0, 0x74(t2)
        lw t3, 0x74(t0)
        jal belt_
        addiu a1, t3, 0x1C
        lw t0, 0x20(sp)
        lw t1, 0x84(t0)
        lw t2, PHASE(t1)
        addiu t2, t2, 4
        sltiu t3, t2, 48
        bnez t3, _display
        nop
        or t2, r0, r0
        _display:
        sw t2, PHASE(t1)
        li t3, MundoFireArt.frames
        addu t3, t3, t2
        lw t3, 0(t3)
        lw t4, 0x74(t0)
        sw t3, 0x50(t4)
        // Native wpProcessUpdateAttackRecords owns decrement and expiry.
        // Arm a 30-tick cooldown on each fresh hurt or shield interaction.
        addiu t2, t1, 0x214
        addiu t3, t1, 0x234
        _record:
        lw t4, 0(t2)
        beqz t4, _next
        lhu t5, 4(t2)
        andi t6, t5, 0xC000
        beqz t6, _next
        andi t6, t5, 0x1F8
        bnez t6, _next
        ori t5, t5, 0xF0
        sh t5, 4(t2)
        _next:
        addiu t2, t2, 8
        bne t2, t3, _record
        nop
        b _out
        or v0, r0, r0
        _die:
        lli v0, 1
        _out:
        lw ra, 0x24(sp)
        jr ra
        addiu sp, sp, 0x28
    }
}
