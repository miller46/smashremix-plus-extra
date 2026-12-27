// CharEnvColor runs on the battle and menu draw paths. Re-select every
// visible piece, including normal hands, from the current actor on every draw.
scope PrimeLook {
    include "./panels.asm"
    scope update_: {
        lw t0,0x9C8(a0)
        beqz t0,_return
        nop
        // Attribute-relative external moveable pointer into this actor's
        // relocated model. No shared writable display lists or skin handles.
        lw t0,ANCHOR(t0)
        li t1,MODEL_OFFSET
        subu t0,t0,t1
        lui t1,0x8000
        sltu t1,t0,t1
        bnez t1,_return
        nop
        li t1,MODEL_LIMIT
        sltu t1,t1,t0
        bnez t1,_return
        andi t1,t0,7
        bnez t1,_return
        nop
        lw t1,0x24(a0)
        lw t2,4(a0)
        beqz t2,_return
        nop
        lw t2,0x78(t2)
        lbu t3,0x10(a0)
        sltiu t4,t3,PAINT_COUNT
        bnez t4,_valid
        nop
        or t3,r0,r0
        _valid:
        sll t3,t3,7
        li t4,models
        addu t4,t4,t3
        or t8,r0,r0
        or v0,r0,r0
        or v1,r0,r0
        lli t5,Prime.DRIVE
        beq t1,t5,_truck
        lli t5,Prime.RAM
        beq t1,t5,_truck
        lli t5,Prime.FOLD
        bne t1,t5,_unfold
        nop
        li t5,0x41300000
        sltu t6,t2,t5
        beqz t6,_truck
        nop
        b _install
        nop
        _unfold:
        lli t5,Prime.UNFOLD
        bne t1,t5,_thumb
        nop
        li t5,0x40C00000
        sltu t6,t2,t5
        bnez t6,_truck
        nop
        b _install
        nop
        _thumb:
        lli t5,0xBD
        bne t1,t5,_axe
        nop
        li t5,0x41200000
        sltu t6,t2,t5
        bnez t6,_install
        nop
        li t5,0x42480000
        sltu t6,t2,t5
        beqz t6,_install
        nop
        li t8,APPROVAL
        b _install
        nop
        _axe:
        lli t5,Prime.AXE
        bne t1,t5,_boost
        nop
        li t5,0x40A00000
        sltu t6,t2,t5
        bnez t6,_install
        nop
        li t5,0x41E00000
        sltu t6,t2,t5
        beqz t6,_install
        nop
        li t8,ENERGON
        b _install
        nop
        _boost:
        lli t5,Prime.BOOST
        bne t1,t5,_install
        nop
        // 7..9 ignition, 10..18 thrust, 19..22 taper. A status change
        // always selects the normal boot displays, including early landing.
        li t5,0x40E00000
        sltu t6,t2,t5
        bnez t6,_install
        nop
        li t5,0x41B80000
        sltu t6,t2,t5
        beqz t6,_install
        nop
        li v0,IGNITION_L
        li v1,IGNITION_R
        li t5,0x41200000
        sltu t6,t2,t5
        bnez t6,_install
        nop
        li t5,0x41980000
        sltu t6,t2,t5
        beqz t6,_install
        nop
        li v0,JETS_L
        li v1,JETS_R
        b _install
        nop
        _truck:
        addiu t4,t4,64
        _install:
        li t3,offsets
        lli t5,16
        _loop:
        lhu t6,0(t3)
        addu t7,a0,t6
        lw t7,0(t7)
        beqz t7,_next
        nop
        lw t9,0(t4)
        beqz v0,_hand
        lli at,0x944
        beq t6,at,_left
        lli at,0x958
        bne t6,at,_commit
        nop
        b _commit
        or t9,v1,r0
        _left:
        b _commit
        or t9,v0,r0
        _hand:
        lli at,0x928
        bne t6,at,_commit
        nop
        beqz t8,_commit
        nop
        or t9,t8,r0
        _commit:
        addu t9,t0,t9
        sw t9,0x50(t7)
        _next:
        addiu t3,t3,2
        addiu t4,t4,4
        addiu t5,t5,-1
        bnez t5,_loop
        nop
        _return:
        jr ra
        nop
    }
    scope render_update_: {
        addiu sp,sp,-0x50
        sw ra,0(sp)
        sw at,4(sp)
        sw v0,8(sp)
        sw v1,12(sp)
        sw a0,16(sp)
        sw a1,20(sp)
        sw a2,24(sp)
        sw a3,28(sp)
        sw t0,32(sp)
        sw t1,36(sp)
        sw t2,40(sp)
        sw t3,44(sp)
        sw t4,48(sp)
        sw t5,52(sp)
        sw t6,56(sp)
        sw t7,60(sp)
        sw t8,64(sp)
        sw t9,68(sp)
        jal update_
        or a0,s8,r0
        lw ra,0(sp)
        lw at,4(sp)
        lw v0,8(sp)
        lw v1,12(sp)
        lw a0,16(sp)
        lw a1,20(sp)
        lw a2,24(sp)
        lw a3,28(sp)
        lw t0,32(sp)
        lw t1,36(sp)
        lw t2,40(sp)
        lw t3,44(sp)
        lw t4,48(sp)
        lw t5,52(sp)
        lw t6,56(sp)
        lw t7,60(sp)
        lw t8,64(sp)
        lw t9,68(sp)
        addiu sp,sp,0x50
        j CharEnvColor.override_env_color_._return
        nop
    }
}
