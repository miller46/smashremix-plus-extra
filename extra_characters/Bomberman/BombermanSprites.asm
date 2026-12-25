// Draft for package adoption after coordinator's compiled native checks.
// Three original source quads, each in one native attached drawing GObj.
// No persistent global handles, fighter scratch, or new skeleton/figatree rows.
// Native US: gcMakeGObjSPAfter=80009968, gcAddDObjForGObj=800092D0,
// gcAddXObjForDObjFixed=80008CC0, gcEjectGObj=80009A84.
scope BombermanSprites {
    constant MAGIC(0x424D5350)
    constant OWNED_LINK_HEAD(0x80046724) // native GObj link13, not a private list
    constant FIGHTER_LINK_HEAD(0x800466FC)
    constant JOINT_ARRAY(0x8E8)
    constant HEADER_BYTES(0x70)
    constant ROW_BYTES(0x20)

    // a0 is only compared to live native list members before dereference.
    // v0 live FTStruct, or zero. Bounded list traversal never follows owner.
    scope live_fighter_: {
        li t8,FIGHTER_LINK_HEAD
        lw t8,0(t8)
        lli t9,16
        _scan:
        beqz t8,_none
        nop
        beq t8,a0,_found
        addiu t9,t9,-1
        beqz t9,_none
        nop
        b _scan
        lw t8,4(t8)
        _found:
        jr ra
        lw v0,0x84(t8)
        _none:
        jr ra
        or v0,r0,r0
    }

    // Only our already-owned native GObj may call this. v0=valid actor,
    // v1=live owner FTStruct. Reacquire all fighter joints on every call.
    // On invalid input this performs no allocation, destruction or owner write.
    scope refresh_: {
        addiu sp,sp,-0x30
        sw ra,0x14(sp)
        sw s0,0x18(sp)
        sw s1,0x1C(sp)
        sw s2,0x20(sp)
        or s0,a0,r0
        lw t0,0(s0)
        li t1,MAGIC
        subu t0,t0,t1
        sltiu t1,t0,3
        beqz t1,_invalid
        sw t0,0x24(sp)
        jal live_fighter_
        lw a0,0x84(s0)
        beqz v0,_invalid
        or s1,v0,r0
        lw t0,4(s1)
        lw t1,0x84(s0)
        bne t0,t1,_invalid
        nop
        lw t0,8(s1)
        lli t1,Character.id.BOMBERMAN
        bne t0,t1,_invalid
        nop
        lw s2,0x74(s0)
        beqz s2,_invalid
        nop
        lw t0,4(s2)
        bne t0,s0,_invalid
        nop
        lw t0,0x7C(s2) // raw FTStruct identity in own unanimated DObj.anim_frame
        bne t0,s1,_invalid
        nop
        lw t0,0x14(s2)
        lli t1,1
        bne t0,t1,_invalid
        nop
        lbu t0,0x56(s2)
        lli t1,3
        bne t0,t1,_invalid
        nop
        lw t0,0x58(s2)
        beqz t0,_invalid
        nop
        lbu t0,4(t0)
        lli t1,0x12
        bne t0,t1,_invalid
        nop
        lw t0,0x5C(s2)
        beqz t0,_invalid
        nop
        lbu t0,4(t0)
        lli t1,0x27
        bne t0,t1,_invalid
        nop
        lw t0,0x60(s2)
        beqz t0,_invalid
        nop
        lbu t0,4(t0)
        lli t1,0x20
        bne t0,t1,_invalid
        nop
        li t0,Character.BOMBERMAN_file_7_ptr
        lw t0,0(t0)
        beqz t0,_invalid
        nop
        lw t1,0(t0)
        li t2,MAGIC
        bne t1,t2,_invalid
        nop
        lw t1,4(t0)
        lli t2,3
        bne t1,t2,_invalid
        nop
        lw t1,8(t0)
        sltiu t2,t1,HEADER_BYTES
        bnez t2,_invalid
        nop
        lui t2,1
        sltu t2,t1,t2
        beqz t2,_invalid
        addu t1,t1,t0
        lw t2,0x24(sp)
        sll t2,t2,5
        addu t2,t2,t0
        addiu t2,t2,0x10
        lw t3,4(t2)
        addiu t4,t0,HEADER_BYTES
        sltu t4,t3,t4
        bnez t4,_invalid
        addiu t4,t3,8
        sltu t4,t1,t4
        bnez t4,_invalid
        andi t4,t3,7
        bnez t4,_invalid
        nop
        lw t4,0(t2)
        sltiu t5,t4,37
        beqz t5,_invalid
        sll t4,t4,2
        addu t4,t4,s1
        lw t4,JOINT_ARRAY(t4)
        beqz t4,_invalid
        nop
        sw t4,0x84(s2) // reacquired live attachment
        sw t3,0x50(s2) // reacquired current loaded resource DL
        lw t3,8(t2)
        sw t3,0x1C(s2)
        lw t3,12(t2)
        sw t3,0x20(s2)
        lw t3,16(t2)
        sw t3,0x24(s2)
        // Only the third sprite belongs to the helmet. Exclude inherited
        // capture and damage animations which use neck translation normally.
        lw t5,0x24(sp)
        lli t6,2
        bne t5,t6,_flex_done
        nop
        lw t5,0x24(s1)
        addiu t6,t5,-0xA
        sltiu t6,t6,4          // Idle, Walk1..3
        bnez t6,_flex
        addiu t6,t5,-0xF
        sltiu t6,t6,13         // Dash through FallAerial
        bnez t6,_flex
        addiu t6,t5,-0x1F
        sltiu t6,t6,2          // Light and heavy land
        bnez t6,_flex
        lli t6,Action.FallSpecial
        beq t5,t6,_flex
        lli t6,Action.LandingAirN
        beq t5,t6,_flex
        lli t6,Action.LandingAirD
        bne t5,t6,_flex_done
        nop
        _flex:
        lw t5,0x14(t4)         // reacquired head's parent
        lw t6,0x914(s1)        // joint 7 + four engine joints
        bne t5,t6,_flex_done
        sltiu t6,t5,2
        bnez t6,_flex_done
        nop
        lwc1 f4,0x1C(t5)
        lwc1 f6,0x20(s2)
        lwc1 f8,0x24(t5)
        lwc1 f10,0x24(s2)
        add.s f4,f4,f6
        add.s f8,f8,f10
        swc1 f4,0x20(s2)
        swc1 f8,0x24(s2)
        _flex_done:
        // Source circular sprites are hidden with the owner or attachment.
        // Cloak hides them completely rather than leaving opaque pink circles.
        lw t0,0x84(s0)
        lw t0,0x7C(t0)
        andi t0,t0,1
        bnez t0,_hide
        nop
        lbu t0,0x18D(s1)
        andi t0,t0,1
        bnez t0,_hide
        nop
        lw t0,0xB4C(s1)
        bnez t0,_hide // debugger collision/electric-only display modes
        nop
        lbu t0,0x54(t4)
        andi t0,t0,3
        bnez t0,_hide
        nop
        // Check every live parent, so hidden torso/head hides descendants too.
        or t0,t4,r0
        lli t1,37
        _parents:
        lbu t3,0x54(t0)
        andi t3,t3,2
        bnez t3,_hide
        nop
        lw t0,0x14(t0)
        lli t3,1
        beq t0,t3,_cloak
        addiu t1,t1,-1
        beqz t0,_hide
        nop
        bnez t1,_parents
        nop
        b _hide
        nop
        _cloak:
        lbu t0,0xD(s1)
        sltiu t1,t0,4
        beqz t1,_show
        nop
        li t1,Item.CloakingDevice.cloaked_players
        addu t1,t1,t0
        lbu t1,0(t1)
        bnez t1,_hide
        nop
        _show:
        sb r0,0x54(s2)
        b _valid
        nop
        _hide:
        lli t0,2
        sb t0,0x54(s2)
        _valid:
        lli v0,1
        b _end
        or v1,s1,r0
        _invalid:
        or v0,r0,r0
        or v1,r0,r0
        _end:
        or a0,s0,r0
        lw ra,0x14(sp)
        lw s0,0x18(sp)
        lw s1,0x1C(sp)
        lw s2,0x20(sp)
        jr ra
        addiu sp,sp,0x30
    }

    scope update_: {
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        jal refresh_
        nop
        bnez v0,_end
        nop
        jal 0x80009A84 // only our callback's owned native GObj
        nop
        _end:
        lw ra,0x14(sp)
        jr ra
        addiu sp,sp,0x20
    }

    scope fighter_draw_: {
        li t9,0x800F293C
        j draw_pose_
        lw a1,0x84(a0)
    }

    // a0 = drawn GObj, a1 = Bomberman FTStruct, t9 = native renderer.
    scope draw_pose_: {
        beqz a1,_pass
        nop
        lw t0,8(a1)
        lli t1,Character.id.BOMBERMAN
        bne t0,t1,_pass
        nop
        lw t0,0x24(a1)
        addiu t1,t0,-0xA
        sltiu t1,t1,4          // idle, walks
        bnez t1,_look
        addiu t1,t0,-0xF
        sltiu t1,t1,3          // dash, run, brake
        bnez t1,_look
        lli t1,Action.TurnRun
        bne t0,t1,_pass
        nop
        _look:
        lw t0,0x918(a1)       // joint 8 plus four engine joints
        sltiu t1,t0,2
        bnez t1,_pass
        nop
        lw t2,0x44(a1)
        lw t1,0x34(t0)
        slt t2,r0,t2
        sll t2,t2,31
        sll t3,t1,1
        srl t3,t3,1
        or t3,t3,t2
        beq t3,t1,_pass
        nop
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw t0,0x18(sp)
        sw t1,0x1C(sp)
        jalr t9
        sw t3,0x34(t0)
        lw t0,0x18(sp)
        lw t1,0x1C(sp)
        lw ra,0x14(sp)
        sw t1,0x34(t0)
        jr ra
        addiu sp,sp,0x20
        _pass:
        jr t9
        nop
    }

    scope display_: {
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        jal refresh_
        nop
        beqz v0,_end // no destruction during a camera traversal
        nop
        lw t0,0x74(a0)
        lbu t0,0x54(t0)
        bnez t0,_end
        nop
        li t9,0x80013E68
        jal draw_sprite_
        or a1,v1,r0
        _end:
        lw ra,0x14(sp)
        jr ra
        addiu sp,sp,0x20
    }

    // World translation, camera-facing rotation and ordinary uniform scale.
    // Use the live joint matrix for size without the old partial MVP rewrite.
    // refresh_ restores the source-local point before every camera traversal.
    scope draw_sprite_: {
        addiu sp,sp,-0x28
        sw t9,0x20(sp)
        sw a1,0x24(sp)
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        lw t0,0x74(a0)
        sw t0,0x1C(sp)
        lw a0,0x84(t0)
        lw t1,0x84(a0)
        beqz t1,_skip
        nop
        jal 0x800EDF24 // gmCollisionGetFighterPartsWorldPosition
        addiu a1,t0,0x1C
        lw t0,0x1C(sp)
        lw t1,0x84(t0)
        lw t1,0x84(t1)
        // FTParts.mtx_translate, same row length as the old attachment.
        lwc1 f0,0x50(t1)
        lwc1 f2,0x54(t1)
        lwc1 f4,0x58(t1)
        mul.s f0,f0,f0
        mul.s f2,f2,f2
        mul.s f4,f4,f4
        add.s f0,f0,f2
        add.s f0,f0,f4
        sqrt.s f0,f0
        mfc1 t1,f0
        lui t2,0x4180 // reject invalid or runaway scale (>= 16)
        sltu t2,t1,t2
        beqz t2,_skip
        nop
        beqz t1,_skip
        sw t1,0x40(t0)
        sw t1,0x44(t0)
        sw t1,0x48(t0)
        lw t9,0x20(sp)
        lw a1,0x24(sp)
        jal draw_pose_
        lw a0,0x18(sp)
        _skip:
        lw ra,0x14(sp)
        jr ra
        addiu sp,sp,0x28
    }

    // Call from a balanced initial-script wrapper before tail-jumping to
    // Mario's original internal switch label; also from on_action_changed.
    // a0=fighter GObj. Native link membership and source identity precede writes.
    scope ensure_: {
        addiu sp,sp,-0x50
        sw ra,0x14(sp)
        sw s0,0x18(sp)
        sw s1,0x1C(sp)
        sw s2,0x20(sp)
        sw s3,0x24(sp)
        sw s4,0x28(sp)
        sw s5,0x2C(sp)
        or s0,a0,r0
        jal live_fighter_
        nop
        beqz v0,_end
        or s1,v0,r0
        lw t0,8(s1)
        lli t1,Character.id.BOMBERMAN
        bne t0,t1,_end
        nop
        li t0,Character.BOMBERMAN_file_7_ptr
        lw t0,0(t0)
        beqz t0,_end
        nop
        lw t1,0(t0)
        li t2,MAGIC
        bne t1,t2,_end
        nop
        // Leave alternate renderers and an already installed wrapper alone.
        lw t0,0x2C(s0)
        li t1,0x800F293C
        bne t0,t1,_parts
        nop
        li t1,fighter_draw_
        sw t1,0x2C(s0)
        _parts:
        or s2,r0,r0
        _part:
        li s3,MAGIC
        addu s3,s3,s2
        li t0,OWNED_LINK_HEAD
        lw t0,0(t0)
        lli t1,256
        _scan:
        beqz t0,_create
        nop
        lw t2,0(t0)
        bne t2,s3,_next
        nop
        lw t2,0x84(t0)
        bne t2,s0,_next
        nop
        lw t2,0x74(t0)
        beqz t2,_next
        nop
        lw t2,0x7C(t2)
        beq t2,s1,_advance
        nop
        _next:
        addiu t1,t1,-1
        beqz t1,_end // refuse duplicate creation if bounded inventory is incomplete
        nop
        b _scan
        lw t0,4(t0)
        _create:
        or a0,s3,r0
        li a1,update_
        lli a2,13
        jal 0x80009968
        lui a3,0x8000
        beqz v0,_end
        or s4,v0,r0
        sw s0,0x84(s4)
        or a0,s4,r0
        jal 0x800092D0
        or a1,r0,r0
        beqz v0,_partial
        or s5,v0,r0
        sw s1,0x7C(s5)
        or a0,s5,r0
        lli a1,0x12
        jal 0x80008CC0
        or a2,r0,r0
        beqz v0,_partial
        nop
        or a0,s5,r0
        lli a1,0x27
        jal 0x80008CC0
        or a2,r0,r0
        beqz v0,_partial
        nop
        or a0,s5,r0
        lli a1,0x20
        jal 0x80008CC0
        or a2,r0,r0
        beqz v0,_partial
        nop
        or a0,s4,r0
        jal refresh_
        nop
        beqz v0,_partial
        nop
        or a0,s4,r0
        li a1,display_
        lbu a2,0xD(s0) // same native camera/DL link as owning fighter
        lui a3,0x8000
        addiu t0,r0,-1
        jal 0x80009DF4
        sw t0,0x10(sp)
        b _advance
        nop
        _partial:
        jal 0x80009A84
        or a0,s4,r0
        _advance:
        addiu s2,s2,1
        sltiu t0,s2,3
        bnez t0,_part
        nop
        _end:
        lw ra,0x14(sp)
        lw s0,0x18(sp)
        lw s1,0x1C(sp)
        lw s2,0x20(sp)
        lw s3,0x24(sp)
        lw s4,0x28(sp)
        lw s5,0x2C(sp)
        jr ra
        addiu sp,sp,0x50
    }

    // a0=FTStruct under Character.on_action_changed's existing convention.
    scope on_action_changed_: {
        j ensure_
        lw a0,4(a0)
    }
}
