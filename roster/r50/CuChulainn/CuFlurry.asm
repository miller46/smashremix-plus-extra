// Cu alone. Give the player 16 update ticks between presses, independently
// of the five-tick strokes. Use the same per-actor rapid field as the stock
// interrupt. Zero is a fresh native entry, one is expired, 17 is a new tap.
scope CuFlurry {
    scope listen_: {
        lw t0, 0x84(a0)
        lhu t1, 0x1B4(t0)              // assigned A mask
        lhu t2, 0x1BE(t0)              // new press only
        and t1, t1, t2
        beqz t1, _done
        addiu t2, r0, 17
        sw t2, 0xB1C(t0)
        _done:
        jr ra
        or v0, r0, r0
    }

    scope beat_: {
        lw t0, 0x84(a0)
        lhu t1, 0x1B4(t0)
        lhu t2, 0x1BE(t0)
        and t1, t1, t2
        bnez t1, _reset
        lw t3, 0xB1C(t0)
        beqz t3, _reset
        sltiu t2, t3, 2
        bnez t2, _end_check
        nop
        b _store
        addiu t3, t3, -1
        _reset:
        addiu t3, r0, 17
        _store:
        sw t3, 0xB1C(t0)
        _end_check:
        li a1, CuFlurry.next_
        j 0x800D9480                   // ftAnimEndCheckSetStatus
        nop
    }

    scope next_: {
        lw t0, 0x84(a0)
        lw t1, 0xB1C(t0)
        sltiu t2, t1, 2
        bnez t2, _finish
        nop
        // The native start routine clears the rapid field on each low
        // stroke. Save it across BOTH status changes, with no shared timer.
        addiu sp, sp, -0x20
        sw ra, 0x1C(sp)
        sw t0, 0x18(sp)
        sw t1, 0x14(sp)
        lw t1, 0x24(t0)
        lli t2, 0xDD
        beq t1, t2, _level
        nop
        jal 0x8014F0F4
        nop
        b _resume
        nop
        _level:
        jal 0x8014F3C0
        nop
        _resume:
        lw t0, 0x18(sp)
        lw t1, 0x14(sp)
        lw t2, 0x24(t0)
        addiu t2, t2, -0xDD
        sltiu t2, t2, 2
        beqz t2, _done
        lw ra, 0x1C(sp)
        sw t1, 0xB1C(t0)
        _done:
        jr ra
        addiu sp, sp, 0x20
        _finish:
        j 0x8014F45C
        sw r0, 0xB1C(t0)
    }
}
