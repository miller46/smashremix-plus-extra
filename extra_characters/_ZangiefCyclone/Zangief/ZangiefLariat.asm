scope ZangiefSpin {
    constant GROUND_ACTION(0xE6)
    constant AIR_ACTION(0xE7)
    constant LAUNCHED(0x17C)
    constant STARTED(0x184)
    scope ground_: {
        j initial_
        lli a1,GROUND_ACTION
    }
    scope air_: {
        j initial_
        lli a1,AIR_ACTION
    }
    scope initial_: {
        addiu sp,sp,-0x28
        sw ra,0x20(sp)
        sw a0,0x24(sp)
        lw t0,0x84(a0)
        lw t1,8(t0)
        lli t2,Character.id.ZANGIEF
        bne t1,t2,_end
        nop
        or a2,r0,r0
        lui a3,0x3F80
        jal 0x800E6F24
        sw r0,0x10(sp)
        lw a0,0x24(sp)
        lw t0,0x84(a0)
        sw r0,LAUNCHED(t0)
        sw r0,0x180(t0)
        sw r0,STARTED(t0)
        lw t1,0x9C8(t0)
        lw t1,0x64(t1)
        sb t1,0x148(t0)
        li t1,cleanup_
        sw t1,0xA0C(t0)
        _end:
        lw ra,0x20(sp)
        jr ra
        addiu sp,sp,0x28
    }
    scope cleanup_: {
        lw t0,0x84(a0)
        lw t1,8(t0)
        lli t2,Character.id.ZANGIEF
        bne t1,t2,_end
        nop
        sw r0,LAUNCHED(t0)
        sw r0,0x180(t0)
        jr ra
        sw r0,STARTED(t0)
        _end:
        jr ra
        nop
    }
    scope main_: {
        lw t0,0x84(a0)
        lw t1,0x24(t0)
        lli t2,AIR_ACTION
        xor t1,t1,t2
        sltu t1,r0,t1
        // Active [8,22) in the air or [8,32) grounded.
        sll t2,t1,3
        sll t3,t1,1
        addu t2,t2,t3
        addiu t2,t2,22
        lwc1 f4,0x78(a0)
        trunc.w.s f6,f4
        mfc1 t3,f6
        nop
        sltu t4,t3,t2
        sltiu t5,t3,8
        xor t4,t5,t4
        sw t4,LAUNCHED(t0)
        addiu t2,t2,12
        sltu t2,t3,t2
        beqz t2,_done
        nop
        bnez t3,_record
        nop
        lw t2,STARTED(t0)
        bnez t2,_done
        nop
        jr ra
        nop
        _record:
        lli t1,1
        jr ra
        sw t1,STARTED(t0)
        _done:
        j 0x800DEE54
        sw r0,LAUNCHED(t0)
    }
    scope physics_: {
        lw t0,0x84(a0)
        lw t1,0x14C(t0)
        bnez t1,_air
        nop
        lw t1,LAUNCHED(t0)
        beqz t1,_ground
        nop
        lb t1,0x1C2(t0)
        lw t2,0x44(t0)
        mult t1,t2
        mflo t1
        mtc1 t1,f4
        lui t1,0x3E00
        mtc1 t1,f6
        cvt.s.w f4,f4
        mul.s f4,f4,f6
        swc1 f4,0x60(t0)
        _ground:
        j 0x800D8BB4
        nop
        _air:
        j 0x800D90E0
        nop
    }
    scope collision_: {
        lw t0,0x84(a0)
        lw t1,0x14C(t0)
        bnez t1,_air
        nop
        li a1,depart_
        j 0x800DDDDC
        nop
        _air:
        li a1,land_
        j 0x800DE6E4
        nop
    }
    scope depart_: {
        lw a0,0x84(a0)
        j 0x800DEEC8
        nop
    }
    scope land_: {
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        jal 0x800DEE98
        lw a0,0x84(a0)
        lw a0,0x18(sp)
        lw ra,0x14(sp)
        j 0x800DEE54
        addiu sp,sp,0x20
    }
    // Chain Remix's existing weapon check. Never write persistent player
    // invulnerability, never touch items, hand attacks, reflects or grabs.
    scope weapon_filter_: {
        OS.patch_start(0x60CF4,0x800E54F4)
        j weapon_filter_
        nop
        OS.patch_end()
        lw t2,8(s7)
        lli at,Character.id.ZANGIEF
        bne t2,at,_original
        nop
        lw t2,0x24(s7)
        andi t2,t2,0xFFFE
        lli at,GROUND_ACTION
        bne t2,at,_original
        nop
        lw t2,LAUNCHED(s7)
        beqz t2,_original
        nop
        or t6,r0,r0
        _original:
        j Item.FranklinBadge.grant_projectile_immunity_
        nop
    }
}
