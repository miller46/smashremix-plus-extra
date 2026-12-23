// Return a red overlay for this actor's current percent and clock.
    // 64, 32 and 16 ticks per breath. Never mutate a shared palette.
    scope pulse_: {
        blez a0,_end
        or v0,r0,r0
        slti t0,a0,121
        bnez t0,_clock
        nop
        lli a0,120
        _clock:
        li t0,Global.frame_counter
        lw t1,0(t0)
        slti t2,a0,40
        bnez t2,_slow
        nop
        slti t2,a0,85
        beqz t2,_index
        nop
        b _index
        srl t1,t1,1
        _slow:
        srl t1,t1,2
        _index:
        andi t1,t1,15
        sll t0,a0,4
        addu t0,t0,t1
        li t1,AchillesMovesData.pulse_alpha
        addu t0,t0,t1
        lbu t2,0(t0)
        li v0,0xF51C0A00
        or v0,v0,t2
        _end:
        jr ra
        nop
    }
