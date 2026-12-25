scope GyaradosCoats {
    constant BREATH(0x3a5c0)
    constant SURGE(0x3e618)
    constant BEAM(0x38c78)
    constant EMPTY(0xc890)
    OS.align(4)
    offsets:
    dw 0x12408,0x128f0,0x12e78,0x137d0,0x141e0,0x15968,0x171a0,0x17a58,0x17f18,0x18358,0x18988,0x18fb8,0x19678,0x19d90,0x1a418,0x1aa38,0x1af30,0x1b478
    dw 0x1bc08,0x1bf30,0x1c278,0x1c8c0,0x1d470,0x1f238,0x211e0,0x217e8,0x219b8,0x21f88,0x22348,0x22708,0x22ac8,0x22f80,0x23338,0x23738,0x23a40,0x23d48
    dw 0x244d8,0x24800,0x24b48,0x25190,0x25d40,0x27b08,0x29ab0,0x2a0b8,0x2a288,0x2a858,0x2ac18,0x2afd8,0x2b398,0x2b850,0x2bc08,0x2c008,0x2c310,0x2c618
    dw 0x2cda8,0x2d0d0,0x2d418,0x2da60,0x2e610,0x303d8,0x32380,0x32988,0x32b58,0x33128,0x334e8,0x338a8,0x33c68,0x34120,0x344d8,0x348d8,0x34be0,0x34ee8

    scope changed_: {
        lw t0,8(a0)
        lli t1,Character.id.GYARADOS
        bne t0,t1,_finish
        nop
        lw t0,0x14C(a0)
        bnez t0,_air
        lbu t1,0xD(a0)
        sltiu t0,t1,4
        beqz t0,_air
        sll t1,t1,2
        li t0,GyaradosSpecials.stalled
        addu t0,t0,t1
        sw r0,0(t0)
        _air:
        li t0,Character.GYARADOS_file_4_ptr
        lw t0,0(t0)
        beqz t0,_finish
        nop
        // Select a display for this actor only. Any other status, including
        // interruption, restores the original empty accessory display.
        lw t3,4(a0)
        beqz t3,_finish
        nop
        lw t4,0x930(a0)
        beqz t4,_coat
        nop
        lw t5,4(t4)
        bne t5,t3,_coat
        nop
        li t5,BREATH
        addiu t6,a1,-0xE4
        sltiu t6,t6,2
        bnez t6,_set
        nop
        li t5,BEAM
        addiu t6,a1,-0xE6
        sltiu t6,t6,2
        bnez t6,_set
        nop
        li t5,SURGE
        lli t6,0xEB
        beq a1,t6,_set
        lli t6,0xEE
        beq a1,t6,_set
        nop
        li t5,EMPTY
        _set:
        addu t5,t5,t0
        sw t5,0x50(t4)
        _coat:
        lbu t1,0x10(a0)
        sltiu t2,t1,4
        beqz t2,_finish
        nop
        sll t2,t1,6
        sll t1,t1,3
        addu t2,t2,t1
        li t1,offsets
        addu t1,t1,t2

        lw t4,0x8fc(a0)
        beqz t4,_next0
        nop
        lw t5,4(t4)
        bne t5,t3,_next0
        nop
        lw t5,0(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next0:

        lw t4,0x900(a0)
        beqz t4,_next1
        nop
        lw t5,4(t4)
        bne t5,t3,_next1
        nop
        lw t5,4(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next1:

        lw t4,0x904(a0)
        beqz t4,_next2
        nop
        lw t5,4(t4)
        bne t5,t3,_next2
        nop
        lw t5,8(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next2:

        lw t4,0x908(a0)
        beqz t4,_next3
        nop
        lw t5,4(t4)
        bne t5,t3,_next3
        nop
        lw t5,12(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next3:

        lw t4,0x914(a0)
        beqz t4,_next4
        nop
        lw t5,4(t4)
        bne t5,t3,_next4
        nop
        lw t5,16(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next4:

        lw t4,0x918(a0)
        beqz t4,_next5
        nop
        lw t5,4(t4)
        bne t5,t3,_next5
        nop
        lw t5,20(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next5:

        lw t4,0x91c(a0)
        beqz t4,_next6
        nop
        lw t5,4(t4)
        bne t5,t3,_next6
        nop
        lw t5,24(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next6:

        lw t4,0x920(a0)
        beqz t4,_next7
        nop
        lw t5,4(t4)
        bne t5,t3,_next7
        nop
        lw t5,28(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next7:

        lw t4,0x924(a0)
        beqz t4,_next8
        nop
        lw t5,4(t4)
        bne t5,t3,_next8
        nop
        lw t5,32(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next8:

        lw t4,0x934(a0)
        beqz t4,_next9
        nop
        lw t5,4(t4)
        bne t5,t3,_next9
        nop
        lw t5,36(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next9:

        lw t4,0x938(a0)
        beqz t4,_next10
        nop
        lw t5,4(t4)
        bne t5,t3,_next10
        nop
        lw t5,40(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next10:

        lw t4,0x93c(a0)
        beqz t4,_next11
        nop
        lw t5,4(t4)
        bne t5,t3,_next11
        nop
        lw t5,44(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next11:

        lw t4,0x940(a0)
        beqz t4,_next12
        nop
        lw t5,4(t4)
        bne t5,t3,_next12
        nop
        lw t5,48(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next12:

        lw t4,0x944(a0)
        beqz t4,_next13
        nop
        lw t5,4(t4)
        bne t5,t3,_next13
        nop
        lw t5,52(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next13:

        lw t4,0x94c(a0)
        beqz t4,_next14
        nop
        lw t5,4(t4)
        bne t5,t3,_next14
        nop
        lw t5,56(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next14:

        lw t4,0x950(a0)
        beqz t4,_next15
        nop
        lw t5,4(t4)
        bne t5,t3,_next15
        nop
        lw t5,60(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next15:

        lw t4,0x954(a0)
        beqz t4,_next16
        nop
        lw t5,4(t4)
        bne t5,t3,_next16
        nop
        lw t5,64(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next16:

        lw t4,0x958(a0)
        beqz t4,_next17
        nop
        lw t5,4(t4)
        bne t5,t3,_next17
        nop
        lw t5,68(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next17:

        _finish:
        j GyaradosGrabs.on_action_changed_
        nop
    }
}
