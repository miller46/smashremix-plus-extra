// Twelve-frame medical pulse. Purely visual. The attack follows Mundo's
// shoulder, never the fading pulse, even if the effect pool is exhausted.
include "./pulse_data.asm"
scope MundoPulse {
    OS.align(16)
    projectile:
    dw 0, 0x15, MundoPulseArt.file_ptr, 0, 0x1C000000
    dw update_, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0

    scope emit_: {
        addiu sp, sp, -0x40
        sw ra, 0x3C(sp)
        sw s1, 0x38(sp)
        sw a0, 0x34(sp)
        lw s1, 0x84(a0)
        lw t0, 0x74(a0)
        lw t1, 0x1C(t0)
        sw t1, 0x20(sp)
        lui t1, 0x43E0 // chest height 448
        mtc1 t1, f6
        lwc1 f4, 0x20(t0)
        add.s f4, f4, f6
        swc1 f4, 0x24(sp)
        lw t1, 0x24(t0)
        sw t1, 0x28(sp)
        li a1, projectile
        addiu a2, sp, 0x20
        jal 0x801655C8
        or a3, r0, r0
        beqz v0, _sound
        nop
        lw t0, 0x84(v0)
        sw r0, 0x100(t0)
        sb r0, 0x144(t0)
        sw r0, 0x268(t0)
        sw r0, 0x20(t0)
        lui t1, 0x4210 // the pulse trails behind as Mundo rises
        sw t1, 0x24(t0)
        sw r0, 0x28(t0)
        _sound:
        jal FGM.play_
        lli a0, FGM.hit.ELECTRIC_M
        lw s1, 0x38(sp)
        lw ra, 0x3C(sp)
        jr ra
        addiu sp, sp, 0x40
    }

    scope update_: {
        lw t0, 0x84(a0)
        lw t1, 0x268(t0)
        addiu t1, t1, 4
        sltiu t2, t1, 48
        beqz t2, _end
        lli v0, 1
        sw t1, 0x268(t0)
        li t2, MundoPulseArt.frames
        addu t2, t2, t1
        lw t2, 0(t2)
        lw t3, 0x74(a0)
        sw t2, 0x50(t3)
        or v0, r0, r0
        _end:
        jr ra
        nop
    }
}
