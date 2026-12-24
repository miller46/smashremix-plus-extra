scope DragoniteCoats {
    constant BREATH(0x316a0)
    constant BEAM(0x30008)
    constant EMPTY(0xc890)
    OS.align(4)
    offsets:
    dw 0x13028,0x177a0,0x1ac00
    dw 0x1eab8,0x21d80,0x235b0
    dw 0x24708,0x279d0,0x29200
    dw 0x2a358,0x2d620,0x2ee50

    scope changed_: {
        lw t0,8(a0)
        lli t1,Character.id.DRAGONITE
        bne t0,t1,_finish
        nop
        li t0,Character.DRAGONITE_file_4_ptr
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
        li t5,EMPTY
        _set:
        addu t5,t5,t0
        sw t5,0x50(t4)
        _coat:
        lbu t1,0x10(a0)
        sltiu t2,t1,4
        beqz t2,_finish
        nop
        sll t2,t1,3
        sll t1,t1,2
        addu t2,t2,t1
        li t1,offsets
        addu t1,t1,t2

        lw t4,0x900(a0)
        beqz t4,_next0
        nop
        lw t5,4(t4)
        bne t5,t3,_next0
        nop
        lw t5,0(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next0:

        lw t4,0x918(a0)
        beqz t4,_next1
        nop
        lw t5,4(t4)
        bne t5,t3,_next1
        nop
        lw t5,4(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next1:

        lw t4,0x934(a0)
        beqz t4,_next2
        nop
        lw t5,4(t4)
        bne t5,t3,_next2
        nop
        lw t5,8(t1)
        addu t5,t5,t0
        sw t5,0x50(t4)
        _next2:

        _finish:
        j DragoniteGrabs.on_action_changed_
        nop
    }
}
