// The gun and worm are ordinary animation tracks. No persistent display overrides.
scope JimB {
    OS.align(16)
    bolt:
    dw 0, 1, bolt_file, 0, 0x1C000000
    dw tick_, 0x80167C04, hit_, hit_, hit_, hit_, 0x80168A14, hit_, 0, 0, 0
    bolt_file:; dw 0

    scope tick_: {
        j 0x80167FE8
        lw a0,0x84(a0)
    }
    scope hit_: {
        jr ra
        lli v0,1
    }
    muzzle:; float32 -49.0, -172.0, 49.0
    scope fire_: {
        addiu sp,sp,-0x40
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        sw s1,0x30(sp)
        lw s1,0x84(a0)
        lw a0,0x930(s1) // accessory, engine part 18
        beqz a0,_end
        nop
        li t0,muzzle
        lw t1,0(t0)
        sw t1,0x20(sp)
        lw t1,4(t0)
        sw t1,0x24(sp)
        lw t1,8(t0)
        sw t1,0x28(sp)
        jal 0x800EDF24
        addiu a1,sp,0x20
        sw r0,0x28(sp)
        // Use the weapon data relocated with this actor's main file. The
        // constructor dereferences the cell during the call, before returning.
        lw t0,0x9C8(s1)
        lw t1,0x34C(t0)
        beqz t1,_end
        nop
        li t0,bolt_file
        sw t1,0(t0)
        lw a0,0x18(sp)
        li a1,bolt
        addiu a2,sp,0x20
        jal 0x801655C8
        lui a3,0x8000
        beqz v0,_end
        nop
        lw t0,0x84(v0)
        lli t1,16
        sw t1,0x268(t0)
        lw t1,0x18(t0)
        mtc1 t1,f4
        cvt.s.w f4,f4
        lui t1,0x4310 // 144 per tick
        mtc1 t1,f6
        mul.s f4,f4,f6
        swc1 f4,0x20(t0)
        sw r0,0x24(t0)
        sw r0,0x28(t0)
        lw t1,0x18(t0)
        bgez t1,_sfx
        nop
        lw t0,0x74(v0)
        li t1,0x40490FDB
        sw t1,0x38(t0)
        _sfx:
        jal 0x800269C0
        lli a0,EarthwormJimSounds.FGM.ZAP
        _end:
        lw s1,0x30(sp)
        lw ra,0x14(sp)
        jr ra
        addiu sp,sp,0x40
    }

    scope gun_g_: {
        j begin_
        lli a1,0xE4
    }
    scope gun_a_: {
        j begin_
        lli a1,0xE5
    }
    scope whip_g_: {
        j begin_
        lli a1,0xE6
    }
    scope whip_a_: {
        j begin_
        lli a1,0xE7
    }
    scope spin_g_: {
        j begin_
        lli a1,0xEB
    }
    scope spin_a_: {
        j begin_
        lli a1,0xEE
    }
    scope begin_: {
        or a2,r0,r0
        // Repeating the neutral shot seeks the ready pose instead of redrawing.
        repeat_:
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        lui a3,0x3F80
        jal 0x800E6F24
        sw r0,0x10(sp)
        lw a0,0x18(sp)
        lw t0,0x84(a0)
        sw r0,0x17C(t0) // consumed release / lift
        sw r0,0x180(t0) // positive time observed
        lw t1,0x24(t0)
        sltiu t1,t1,0xEB
        bnez t1,_done
        nop
        jal jumps_
        nop
        _done:
        lw ra,0x14(sp)
        jr ra
        addiu sp,sp,0x20
    }
    scope jumps_: {
        lw t0,0x84(a0)
        lw t1,0x9C8(t0)
        lw t1,0x64(t1)
        jr ra
        sb t1,0x148(t0)
    }

    // All decisions use the current animation clock. Latches are per actor.
    scope main_: {
        lw t0,0x84(a0)
        lw t1,0x24(t0)
        lwc1 f4,0x78(a0)
        mtc1 r0,f6
        c.lt.s f4,f6
        nop
        bc1t _finish
        nop
        c.eq.s f4,f6
        nop
        bc1f _playing
        nop
        lw t2,0x180(t0)
        beqz t2,_return
        nop
        b _finish
        nop
        _playing:
        lli t2,1
        sw t2,0x180(t0)
        sltiu t2,t1,0xEB
        beqz t2,_spin
        nop
        sltiu t2,t1,0xE6
        beqz t2,_whip
        nop
        lui t2,0x4190 // 18
        mtc1 t2,f6
        c.le.s f6,f4
        nop
        bc1t _finish
        nop
        lui t2,0x40C0 // 6
        mtc1 t2,f6
        c.lt.s f4,f6
        nop
        bc1t _return
        nop
        lw t2,0x17C(t0)
        bnez t2,_held
        nop
        lli t2,1
        j fire_
        sw t2,0x17C(t0)
        _held:
        lui t2,0x4140 // 12
        mtc1 t2,f6
        c.lt.s f4,f6
        nop
        bc1t _return
        nop
        lhu t2,0x1BC(t0)
        andi t2,t2,0x4000
        beqz t2,_return
        nop
        or a1,t1,r0
        j begin_.repeat_
        lui a2,0x40A0 // frame 5, seven ticks per shot
        _whip:
        lui t2,0x4220 // 40
        mtc1 t2,f6
        c.le.s f6,f4
        nop
        bc1t _finish
        nop
        _return:
        jr ra
        nop
        _spin:
        lui t2,0x4228 // 42
        mtc1 t2,f6
        c.le.s f6,f4
        nop
        bc1t _finish
        nop
        lui t2,0x40C0
        mtc1 t2,f6
        c.lt.s f4,f6
        nop
        bc1t _return
        nop
        lw t2,0x17C(t0)
        bnez t2,_return
        nop
        lli t2,1
        sw t2,0x17C(t0)
        lw t2,0x14C(t0)
        bnez t2,_return
        nop
        j depart_
        nop
        _finish:
        sltiu t2,t1,0xEB
        beqz t2,_helpless
        nop
        j 0x800DEE54
        nop
        _helpless:
        addiu sp,sp,-0x28
        sw ra,0x20(sp)
        sw a0,0x24(sp)
        li a1,0x3F400000
        or a2,r0,r0
        lli a3,1
        lli t0,1
        sw t0,0x10(sp)
        lui t0,0x3F80
        sw t0,0x14(sp)
        jal 0x801438F0
        sw r0,0x18(sp)
        lw a0,0x24(sp)
        lw ra,0x20(sp)
        j jumps_
        addiu sp,sp,0x28
    }
    scope physics_: {
        lw t0,0x84(a0)
        lw t1,0x14C(t0)
        bnez t1,_air
        nop
        j 0x800D8BB4
        nop
        _air:
        lw t1,0x24(t0)
        sltiu t1,t1,0xEB
        bnez t1,_fall
        nop
        lw t1,0x17C(t0)
        beqz t1,_fall
        nop
        lwc1 f4,0x78(a0)
        lui t1,0x4208 // coast at tick 34
        mtc1 t1,f6
        c.le.s f6,f4
        nop
        bc1t _fall
        nop
        lb t1,0x1C2(t0)
        mtc1 t1,f4
        cvt.s.w f4,f4
        lui t1,0x3EC0
        mtc1 t1,f6
        mul.s f4,f4,f6
        swc1 f4,0x48(t0)
        lui t1,0x4210 // 36 * 28
        jr ra
        sw t1,0x4C(t0)
        _fall:
        j 0x800D90E0
        nop
    }
    scope map_: {
        lw t0,0x84(a0)
        lw t1,0x14C(t0)
        bnez t1,_air
        nop
        li a1,depart_
        j 0x800DDDDC
        nop
        _air:
        lw t1,0x24(t0)
        sltiu t1,t1,0xEB
        beqz t1,_ledge
        nop
        li a1,land_
        j 0x800DE6E4
        nop
        _ledge:
        li a1,land_spin_
        j 0x800DE80C
        nop
    }
    scope depart_: {
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        jal 0x800DEEC8
        lw a0,0x84(a0)
        lw a0,0x18(sp)
        lw t0,0x84(a0)
        lw t1,0x24(t0)
        sltiu t1,t1,0xEB
        bnez t1,_end
        nop
        jal jumps_
        nop
        _end:
        lw ra,0x14(sp)
        jr ra
        addiu sp,sp,0x20
    }
    scope land_: {
        j 0x800DEE98
        lw a0,0x84(a0)
    }
    scope land_spin_: {
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        jal land_
        nop
        lw a0,0x18(sp)
        lli a1,0x3B
        or a2,r0,r0
        lui a3,0x3F80
        jal 0x800E6F24
        sw r0,0x10(sp)
        lw ra,0x14(sp)
        jr ra
        addiu sp,sp,0x20
    }
    OS.align(4)
    quiet:
    Moveset.END_HITBOXES()
    Moveset.END()
    whip:
    Moveset.END_HITBOXES()
    Moveset.WAIT(12)
    Moveset.SFX(EarthwormJimSounds.FGM.CRACK)
    Moveset.WAIT(4)
    Moveset.HITBOX(12,0,0,0,140,5,89,1,1,14,1,0,1,30,0,82,33,0,2)
    Moveset.HITBOX(11,1,0,0,79,0,83,1,1,11,0,0,1,28,0,78,34,0,1)
    Moveset.HITBOX(11,2,0,0,50,0,83,1,1,11,0,0,1,28,0,78,34,0,1)
    Moveset.HITBOX(11,3,0,0,20,0,83,1,1,11,0,0,1,28,0,78,34,0,1)
    Moveset.WAIT(5)
    Moveset.END_HITBOXES()
    Moveset.END()
    rotor:
    Moveset.END_HITBOXES()
    Moveset.WAIT(6)
    Moveset.SFX(0x002B)
    Moveset.WAIT(3)
    Moveset.HITBOX(12,0,0,0,135,5,93,1,1,8,0,0,1,38,0,70,77,0,1)
    Moveset.HITBOX(11,1,0,0,72,0,91,1,1,7,0,0,1,38,0,70,77,0,1)
    Moveset.HITBOX(11,2,0,0,23,0,91,1,1,7,0,0,1,38,0,70,77,0,1)
    Moveset.WAIT(9)
    Moveset.SFX(0x002B)
    Moveset.WAIT(10)
    Moveset.SFX(0x002B)
    Moveset.WAIT(6)
    Moveset.END_HITBOXES()
    Moveset.END()
}

