// Forward input trades height for distance. Holding back rises close
        // to the wall. Once airborne the game owns drift and gravity again.
        lw t1,0x44(t0)
        lb t2,0x1C2(t0)
        bgez t1,_relative
        nop
        subu t2,r0,t2
        _relative:
        slti t3,t2,-23
        bnez t3,_steep
        nop
        slti t3,t2,24
        beqz t3,_long
        nop
        lui t2,0x4200 // 32 horizontal
        b _velocities
        lui t3,0x42A4 // 82 vertical
        _steep:
        lui t2,0x4140 // 12
        b _velocities
        lui t3,0x42B0 // 88
        _long:
        lui t2,0x4258 // 54
        lui t3,0x4294 // 74
        _velocities:
        mtc1 t1,f4
        cvt.s.w f4,f4
        mtc1 t2,f6
        mul.s f4,f4,f6
        swc1 f4,0x48(t0)
        sw t3,0x4C(t0)
