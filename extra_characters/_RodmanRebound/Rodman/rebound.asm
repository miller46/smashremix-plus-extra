// First contact of a dunk only. Use the engine's adjusted floor position,
// then hand the same ball back to the normal terminal map callback.
scope dunk_map_: {
    addiu sp, sp, -0x20
    sw ra, 0x14(sp)
    sw a0, 0x18(sp)
    jal 0x80167B58                  // wpMapTestAllCheckFloor
    nop
    lw t0, 0x18(sp)
    lw t0, 0x84(t0)
    lhu t1, 0x82(t0)               // WPStruct.coll_data.mask_curr
    lhu t2, 0x86(t0)               // mask_stat
    or t1, t1, t2
    andi t1, t1, 0x0421            // either wall or ceiling, including corners
    bnez t1, _remove
    nop
    beqz v0, _end
    nop
    lwc1 f4, 0x24(t0)
    mtc1 r0, f6
    c.lt.s f4, f6
    nop
    bc1f _remove
    nop
    // One short, low pop. Never reset the timer, hit records or jump count.
    li t1, 0x80167C04
    sw t1, 0x27C(t0)               // proc_map for this weapon alone
    lui t1, 0x4196                 // +18.75 vertical
    sw t1, 0x24(t0)
    lui t1, 0x3EC0                 // preserve 3/8 of current horizontal velocity
    mtc1 t1, f4
    lwc1 f6, 0x20(t0)
    mul.s f6, f6, f4
    swc1 f6, 0x20(t0)
    lli t1, 4
    sw t1, 0x104(t0)               // base damage
    lli t1, 68
    sw t1, 0x12C(t0)               // pop up, never a second spike
    lli t1, 45
    sw t1, 0x130(t0)               // growth
    lli t1, 20
    sw t1, 0x138(t0)               // base knockback
    b _end
    or v0, r0, r0
    _remove:
    lli v0, 1
    _end:
    lw ra, 0x14(sp)
    jr ra
    addiu sp, sp, 0x20
}
