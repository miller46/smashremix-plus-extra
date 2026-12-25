include "./grabs_data.asm"
scope GyaradosGrabs {
    OS.align(16)
    // Four private unrendered DObj/FTParts caches, one synchronous anchor per
    // port. DObj90 +FTPartsE0 +owner/busy10 =180 bytes per port,600 total.
    anchor_cache:; fill 0x600
    // a0=captor GObj,a1=genuine29,a2=actual left10 ->v0=private anchor or0.
    // The real native29 basis is normalized by800C9A38. Only its world point
    // is replaced, using real800EDF24 on10, so wrist roll cannot invert victim.
    scope prepare_anchor_: {
        addiu sp,sp,-0x48
        sw ra,0x44(sp)
        sw a0,0x40(sp)
        sw a1,0x3C(sp)
        sw a2,0x38(sp)
        sw r0,0x30(sp)
        beqz a1,_no
        nop
        beqz a2,_no
        nop
        lw t0,0x84(a0)
        beqz t0,_no
        nop
        sw t0,0x34(sp)
        lbu t1,0xD(t0)
        sltiu t2,t1,4
        beqz t2,_no
        nop
        sll t2,t1,8
        sll t1,t1,7
        addu t1,t1,t2
        li t2,anchor_cache
        addu t1,t1,t2
        lw t2,0x170(t1)
        bnez t2,_no // nested same-port service cannot steal this private slot
        nop
        sw t1,0x30(sp)
        lli t2,1
        sw t2,0x170(t1)
        sw t0,0x174(t1)
        sw a0,0x178(t1)
        lw t0,0x24(t0)
        sw t0,0x17C(t1)
        sw a0,4(t1)
        sw t2,0x14(t1) // native DOBJ_PARENT_NULL=1 selects cached world path
        addiu t0,t1,0x90
        sw t0,0x84(t1)
        sw t2,0(t0)
        sb t2,5(t0) // native FTParts full-world cache is valid
        sw a0,0xDC(t0)
        addiu t0,t1,0xE0
        addiu t2,t0,0x40
        _zero:
        sw r0,0(t0)
        addiu t0,t0,4
        bne t0,t2,_zero
        nop
        lui t0,0x3F80
        sw t0,0x11C(t1) // homogeneous1, remaining unused terms0
        addiu a0,t1,0xE0
        jal 0x800C9A38 // actual original29 native orientation, not wrist basis
        lw a1,0x3C(sp)
        jal anchor_token_
        addiu a0,sp,0x30
        beqz v0,_fail
        nop
        lw t0,0x30(sp)
        // The grip socket tracks the bite between the jaws.
        // The native joint point applies actor TopN/default/optional Size once.
        or t1,r0,r0
        sw t1,0x110(t0)
        or t1,r0,r0
        sw t1,0x114(t0)
        or t1,r0,r0
        sw t1,0x118(t0)
        addiu a1,t0,0x110
        jal 0x800EDF24 // actual lip socket ->world translation
        lw a0,0x38(sp)
        jal anchor_token_
        addiu a0,sp,0x30
        beqz v0,_fail
        nop
        b _end
        lw v0,0x30(sp)
        _fail:
        lw a0,0x30(sp)
        jal release_anchor_
        lw a1,0x34(sp)
        _no:
        or v0,r0,r0
        _end:
        lw ra,0x44(sp)
        jr ra
        addiu sp,sp,0x48
    }
    // a0=prepare stack+30; exact owner/node/state tokens after each service.
    scope anchor_token_: {
        lw t0,0x10(a0) // original GObj
        lw t1,4(a0) // original FP
        lw t2,0x84(t0)
        bne t2,t1,_no
        nop
        lw t2,4(t1)
        bne t2,t0,_no
        nop
        lw t2,8(t1)
        lli t3,Character.id.GYARADOS
        bne t2,t3,_no
        nop
        lw t2,0(a0) // private cache
        lw t3,0x170(t2)
        beqz t3,_no
        nop
        lw t3,0x174(t2)
        bne t3,t1,_no
        nop
        lw t3,0x178(t2)
        bne t3,t0,_no
        nop
        lw t3,0x17C(t2)
        lw t2,0x24(t1)
        bne t2,t3,_no
        nop
        lw t2,0x95C(t1)
        lw t3,0xC(a0)
        bne t2,t3,_no
        nop
        lw t2,0x910(t1)
        lw t3,8(a0)
        bne t2,t3,_no
        nop
        jr ra
        lli v0,1
        _no:
        jr ra
        or v0,r0,r0
    }
    // Only the synchronous owner may free the private slot; no actor writes.
    scope release_anchor_: {
        beqz a0,_end
        nop
        lw t0,0x174(a0)
        bne t0,a1,_end
        nop
        sw r0,0x170(a0)
        sw r0,0x174(a0)
        sw r0,0x178(a0)
        sw r0,0x17C(a0)
        _end:
        jr ra
        nop
    }
    // a0=FP, a1=new status. Existing per-character hook, no global code patch.
    scope on_action_changed_: {
        lw t0,8(a0)
        lli t1,Character.id.GYARADOS
        bne t0,t1,_end
        nop
        lw t0,4(a0)
        beqz t0,_end
        nop
        lw t1,0x84(t0)
        bne t1,a0,_end
        nop
        lli t0,Action.Grab
        bne a1,t0,_pull
        nop
        li t0,grab_main_
        sw t0,0x9D4(a0)
        b _ground
        nop
        _pull:
        lli t0,Action.GrabPull
        bne a1,t0,_wait
        nop
        li t0,pull_main_
        sw t0,0x9D4(a0)
        b _ground
        nop
        _wait:
        lli t0,Action.GrabWait
        bne a1,t0,_throw
        nop
        li t0,inspect_
        sw t0,0x9D4(a0) // visual update only
        li t0,wait_interrupt_
        sw t0,0x9DC(a0) // GrabWait input, never status exit
        b _ground
        nop
        _throw:
        addiu t0,a1,-Action.ThrowF
        sltiu t0,t0,2
        beqz t0,_end
        nop
        li t0,throw_main_
        sw t0,0x9D4(a0)
        sw r0,0x17C(a0) // own unused flag0: distinguish valid initial0 from terminal0
        _ground:
        li t0,0x800D8BB4 // authored stationary feet, no inherited Falcon lunge
        sw t0,0x9E0(a0)
        _end:
        jr ra
        nop
    }
    // a0=GObj,a1=expected status, v0=own FP or0. Called before native callbacks.
    scope actor_: {
        lw v0,0x84(a0)
        beqz v0,_no
        nop
        lw t0,4(v0)
        bne t0,a0,_no
        nop
        lw t0,8(v0)
        lli t1,Character.id.GYARADOS
        bne t0,t1,_no
        nop
        lw t0,0x24(v0)
        beq t0,a1,_end
        nop
        _no:
        or v0,r0,r0
        _end:
        jr ra
        nop
    }
    // a0=GObj. Bounded actual live-list membership before dereferencing actor FP.
    scope live_: {
        lui t0,0x8004
        lw t0,0x66FC(t0)
        lli t1,16
        _loop:
        beqz t0,_no
        nop
        beq t0,a0,_found
        nop
        addiu t1,t1,-1
        beqz t1,_no
        nop
        b _loop
        lw t0,4(t0)
        _found:
        lw t1,0(t0)
        lli t2,0x3E8
        bne t1,t2,_no
        nop
        lw v0,0x84(t0)
        beqz v0,_no
        nop
        lw t1,4(v0)
        beq t1,a0,_end
        nop
        _no:
        or v0,r0,r0
        _end:
        jr ra
        nop
    }
    // a0=victim GObj ->v0=captor FP,v1=victim FP, or0. No writes.
    scope pair_: {
        addiu sp,sp,-0x28
        sw ra,0x20(sp)
        sw a0,0x24(sp)
        jal live_
        nop
        beqz v0,_no
        nop
        sw v0,0x18(sp)
        lw a0,0x844(v0)
        beqz a0,_no
        nop
        jal live_
        nop
        beqz v0,_no
        nop
        lw t0,8(v0)
        lli t1,Character.id.GYARADOS
        bne t0,t1,_no
        nop
        lw t0,0x24(v0)
        addiu t0,t0,-Action.GrabPull
        sltiu t0,t0,4
        beqz t0,_no
        nop
        lw t0,0x840(v0)
        lw t1,0x24(sp)
        bne t0,t1,_no
        nop
        lw v1,0x18(sp)
        lw t0,0x24(v1)
        addiu t1,t0,-Action.CapturePulled
        sltiu t1,t1,2
        bnez t1,_end
        nop
        addiu t0,t0,-Action.Thrown1
        sltiu t0,t0,3
        bnez t0,_end
        nop
        _no:
        or v0,r0,r0
        or v1,r0,r0
        _end:
        lw a0,0x24(sp)
        lw ra,0x20(sp)
        jr ra
        addiu sp,sp,0x28
    }
    // a0=valid victim. Temporary slot replacement is synchronous and conditional
    // on reciprocal live ownership. Restore only the still-owned temporary slot.
    scope victim_physics_: {
        addiu sp,sp,-0x38
        sw ra,0x30(sp)
        sw a0,0x34(sp)
        sw r0,0x2C(sp)
        jal pair_
        nop
        beqz v0,_end
        nop
        sw v0,0x20(sp)
        lw t0,4(v0)
        sw t0,0x24(sp)
        lw t0,0x95C(v0)
        sw t0,0x28(sp)
        lw t1,0x910(v0)
        beqz t1,_end
        nop
        sw v1,0x1C(sp) // original victim-FP token across synchronous physics
        or a2,t1,r0
        or a1,t0,r0
        jal prepare_anchor_
        lw a0,0x24(sp)
        beqz v0,_end
        nop
        sw v0,0x2C(sp)
        jal pair_
        lw a0,0x34(sp)
        lw t0,0x20(sp)
        bne v0,t0,_release
        nop
        lw t0,0x1C(sp)
        bne v1,t0,_release
        nop
        lw t1,0x2C(sp)
        sw t1,0x95C(v0)
        lw t0,0x24(v1)
        sltiu t0,t0,Action.Thrown1
        beqz t0,_thrown
        nop
        jal 0x8014A6B4 // actual pulled physics, including native CaptureWait transition
        nop
        b _restore
        nop
        _thrown:
        jal 0x8014AB64 // actual matrix/Euler/full world-position native path
        nop
        _restore:
        lw t0,0x20(sp)
        lw t1,0x24(sp)
        lw t2,0x84(t1)
        bne t2,t0,_release
        nop
        lw t2,4(t0)
        bne t2,t1,_release
        nop
        lw t1,0x95C(t0)
        lw t2,0x2C(sp)
        bne t1,t2,_release
        nop
        lw t1,0x28(sp)
        sw t1,0x95C(t0)
        lw t1,0x34(sp)
        lw t1,0x84(t1)
        lw t2,0x1C(sp)
        bne t1,t2,_release // original29 is restored, but never bind a replacement victim
        nop
        jal install_victim_
        lw a0,0x34(sp)
        _release:
        lw a0,0x2C(sp)
        jal release_anchor_
        lw a1,0x20(sp)
        _end:
        lw ra,0x30(sp)
        jr ra
        addiu sp,sp,0x38
    }
    scope install_victim_: {
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        jal pair_
        nop
        beqz v0,_end
        nop
        li t0,victim_physics_
        sw t0,0x9E0(v1)
        _end:
        lw ra,0x14(sp)
        jr ra
        addiu sp,sp,0x20
    }
    // Own grab update precedes active10..13 search. Native init may install its
    // defaults after frame0 hook; refresh only this actor's capture callback.
    scope grab_main_: {
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        jal actor_
        lli a1,Action.Grab
        beqz v0,_end
        nop
        li t0,capture_
        sw t0,0x83C(v0)
        jal 0x80149A10 // actual native catch flag/window/end update
        nop
        _end:
        lw ra,0x14(sp)
        jr ra
        addiu sp,sp,0x20
    }
    // a0=victim,a1=captor. Native entry runs first using the real enabled29;
    // then the exact held position is updated through the owned hand wrapper.
    scope capture_: {
        addiu sp,sp,-0x30
        sw ra,0x28(sp)
        sw a0,0x2C(sp)
        sw a1,0x24(sp)
        jal live_
        nop
        beqz v0,_end
        nop
        sw v0,0x20(sp) // original victim FP before native capture service
        jal live_
        lw a0,0x24(sp)
        beqz v0,_end
        nop
        sw v0,0x1C(sp) // original captor FP before native capture service
        lw t0,8(v0)
        lli t1,Character.id.GYARADOS
        bne t0,t1,_end
        nop
        lw t0,0x24(v0)
        lli t1,Action.GrabPull
        bne t0,t1,_end
        nop
        lw t0,0x840(v0)
        lw a0,0x2C(sp)
        bne t0,a0,_end
        nop
        lw t0,0x95C(v0)
        beqz t0,_end
        nop
        jal 0x8014A860 // real native takeover/release, capture ownership/status entry
        lw a1,0x24(sp)
        lw a0,0x24(sp)
        jal actor_token_
        lw a1,0x1C(sp)
        beqz v0,_end
        nop
        lw a0,0x2C(sp)
        lw t0,0x84(a0)
        lw t1,0x20(sp)
        bne t0,t1,_end
        nop
        jal victim_physics_
        nop
        _end:
        lw ra,0x28(sp)
        jr ra
        addiu sp,sp,0x30
    }
    // Native GrabWait keeps the completed pull animation. Only move the
    // head and whiskers. Leave the grip and held actor under native control.
    scope inspect_: {
        lw t0,0x84(a0)
        beqz t0,_end
        nop
        lw t1,4(t0)
        bne t1,a0,_end
        nop
        lw t1,8(t0)
        lli t2,Character.id.GYARADOS
        bne t1,t2,_end
        nop
        lw t1,0x24(t0)
        lli t2,Action.GrabWait
        bne t1,t2,_end
        nop
        lw t1,0x840(t0)
        beqz t1,_end
        nop
        lw t1,0xB18(t0) // The engine owns the countdown and default throw.
        sltiu t2,t1,61
        beqz t2,_end
        nop
        lli t2,60
        subu t1,t2,t1
        sll t2,t1,5
        sll t1,t1,4
        addu t1,t1,t2
        li t2,inspection
        addu t2,t2,t1
        lw t3,0x918(t0)
        beqz t3,_end
        nop
        lw t1,4(t3)
        bne t1,a0,_end
        nop
        lw t4,0x920(t0)
        beqz t4,_end
        nop
        lw t1,4(t4)
        bne t1,a0,_end
        nop
        lw t5,0x924(t0)
        beqz t5,_end
        nop
        lw t1,4(t5)
        bne t1,a0,_end
        nop
        lw t6,0x928(t0)
        beqz t6,_end
        nop
        lw t1,4(t6)
        bne t1,a0,_end
        nop
        lw t1,0x0(t2)
        sw t1,0x30(t3)
        lw t1,0x4(t2)
        sw t1,0x34(t3)
        lw t1,0x8(t2)
        sw t1,0x38(t3)
        lw t1,0xC(t2)
        sw t1,0x30(t4)
        lw t1,0x10(t2)
        sw t1,0x34(t4)
        lw t1,0x14(t2)
        sw t1,0x38(t4)
        lw t1,0x18(t2)
        sw t1,0x30(t5)
        lw t1,0x1C(t2)
        sw t1,0x34(t5)
        lw t1,0x20(t2)
        sw t1,0x38(t5)
        lw t1,0x24(t2)
        sw t1,0x30(t6)
        lw t1,0x28(t2)
        sw t1,0x34(t6)
        lw t1,0x2C(t2)
        sw t1,0x38(t6)
        _end:
        jr ra
        nop
    }
    inspection:
    dw 0xbf040000,0xbd080000,0x3c900000,0xbec60000,0x3e400000,0xbf730000,0x3e840000,0x3cd00000,0xbd800000,0xbe800000,0xbd800000,0x3f180000
    dw 0xbf030000,0xbd000000,0x3c900000,0xbed60000,0x3e3e0000,0xbf6d8000,0x3ea10000,0x3cd00000,0xbd600000,0xbe890000,0xbd400000,0x3f128000
    dw 0xbf020000,0xbcf00000,0x3c800000,0xbee60000,0x3e3a0000,0xbf678000,0x3ebd0000,0x3cc00000,0xbd380000,0xbe930000,0xbd000000,0x3f0c0000
    dw 0xbf010000,0xbcd00000,0x3c600000,0xbef40000,0x3e380000,0xbf620000,0x3ed70000,0x3ca00000,0xbd180000,0xbe9b0000,0xbc900000,0x3f060000
    dw 0xbf000000,0xbcc00000,0x3c600000,0xbf008000,0x3e360000,0xbf5c0000,0x3eed0000,0x3c900000,0xbcf00000,0xbea30000,0xbbc00000,0x3eff0000
    dw 0xbefe0000,0xbca00000,0x3c400000,0xbf058000,0x3e320000,0xbf560000,0x3efe0000,0x3c600000,0xbcb00000,0xbea80000,0x3b000000,0x3ef30000
    dw 0xbefb0000,0xbc800000,0x3c200000,0xbf098000,0x3e300000,0xbf508000,0x3f050000,0x3c200000,0xbc800000,0xbeac0000,0x3bc00000,0x3ee60000
    dw 0xbef90000,0xbc400000,0x3c000000,0xbf0c0000,0x3e2e0000,0xbf4a8000,0x3f078000,0x3bc00000,0xbc200000,0xbead0000,0x3c000000,0x3edb0000
    dw 0xbef60000,0xbc000000,0x3b800000,0xbf0d0000,0x3e2c0000,0xbf450000,0x3f078000,0x3b800000,0xbbc00000,0xbeab0000,0x3c000000,0x3ed00000
    dw 0xbef40000,0xbb800000,0x3b000000,0xbf0c8000,0x3e2a0000,0xbf400000,0x3f040000,0x3b000000,0xbb000000,0xbea60000,0x3b800000,0x3ec70000
    dw 0xbef10000,0x00000000,0x00000000,0xbf0a8000,0x3e2a0000,0xbf3a8000,0x3efc0000,0x00000000,0x3b000000,0xbe9f0000,0xbb000000,0x3ebe0000
    dw 0xbeef0000,0x3b800000,0xbb000000,0xbf070000,0x3e2a0000,0xbf360000,0x3eea0000,0xbb000000,0x3b800000,0xbe960000,0xbc000000,0x3eb60000
    dw 0xbeed0000,0x3c000000,0xbb800000,0xbf020000,0x3e2a0000,0xbf318000,0x3ed30000,0xbb000000,0x3b800000,0xbe8a0000,0xbc800000,0x3eb00000
    dw 0xbeea0000,0x3c400000,0xbbc00000,0xbef90000,0x3e280000,0xbf2d8000,0x3eb90000,0xbb800000,0x3bc00000,0xbe7a0000,0xbcd00000,0x3eaa0000
    dw 0xbee80000,0x3c800000,0xbc000000,0xbeed0000,0x3e280000,0xbf2a8000,0x3e9c0000,0xbb800000,0x3bc00000,0xbe5c0000,0xbd080000,0x3ea50000
    dw 0xbee60000,0x3ca00000,0xbc200000,0xbedf0000,0x3e280000,0xbf278000,0x3e7a0000,0xbb800000,0x3bc00000,0xbe3e0000,0xbd300000,0x3ea10000
    dw 0xbee40000,0x3cb00000,0xbc400000,0xbed20000,0x3e280000,0xbf258000,0x3e3e0000,0xbb800000,0x3bc00000,0xbe200000,0xbd580000,0x3e9e0000
    dw 0xbee30000,0x3cd00000,0xbc600000,0xbec40000,0x3e280000,0xbf248000,0x3e040000,0xbbc00000,0x3c000000,0xbe040000,0xbd780000,0x3e9c0000
    dw 0xbee10000,0x3cf00000,0xbc600000,0xbeb80000,0x3e280000,0xbf240000,0x3da00000,0xbbc00000,0x3c200000,0xbdd80000,0xbd8c0000,0x3e9b0000
    dw 0xbee00000,0x3d000000,0xbc800000,0xbeae0000,0x3e260000,0xbf248000,0x3d080000,0xbbc00000,0x3c400000,0xbdac0000,0xbd980000,0x3e9b0000
    dw 0xbedf0000,0x3d080000,0xbc900000,0xbea60000,0x3e260000,0xbf260000,0xbb000000,0xbc000000,0x3c800000,0xbd8c0000,0xbda40000,0x3e9b0000
    dw 0xbede0000,0x3d100000,0xbc900000,0xbea00000,0x3e260000,0xbf288000,0xbce00000,0xbc200000,0x3cc00000,0xbd680000,0xbdac0000,0x3e9d0000
    dw 0xbedd0000,0x3d180000,0xbc900000,0xbe9d0000,0x3e240000,0xbf2b8000,0xbd280000,0xbc400000,0x3cf00000,0xbd580000,0xbdb40000,0x3e9f0000
    dw 0xbedd0000,0x3d200000,0xbc900000,0xbe9e0000,0x3e240000,0xbf2f8000,0xbd300000,0xbc600000,0x3d200000,0xbd600000,0xbdb40000,0x3ea20000
    dw 0xbedd0000,0x3d200000,0xbca00000,0xbea10000,0x3e220000,0xbf348000,0xbd080000,0xbc900000,0x3d480000,0xbd800000,0xbdb40000,0x3ea60000
    dw 0xbedd0000,0x3d200000,0xbca00000,0xbea60000,0x3e220000,0xbf3a0000,0xbc400000,0xbcb00000,0x3d780000,0xbd9c0000,0xbdb00000,0x3eaa0000
    dw 0xbede0000,0x3d200000,0xbc900000,0xbeaf0000,0x3e220000,0xbf408000,0x3cb00000,0xbcd00000,0x3d940000,0xbdc00000,0xbda80000,0x3eb00000
    dw 0xbedf0000,0x3d200000,0xbc900000,0xbeb90000,0x3e200000,0xbf478000,0x3d800000,0xbd000000,0x3dac0000,0xbdf00000,0xbd9c0000,0x3eb60000
    dw 0xbedf0000,0x3d200000,0xbc900000,0xbec50000,0x3e200000,0xbf4f0000,0x3de40000,0xbd180000,0x3dc80000,0xbe140000,0xbd900000,0x3ebc0000
    dw 0xbee10000,0x3d180000,0xbc900000,0xbed20000,0x3e200000,0xbf570000,0x3e280000,0xbd380000,0x3de00000,0xbe320000,0xbd780000,0x3ec40000
    dw 0xbee20000,0x3d100000,0xbc800000,0xbee00000,0x3e200000,0xbf5f0000,0x3e620000,0xbd580000,0x3df40000,0xbe500000,0xbd500000,0x3ecb0000
    dw 0xbee40000,0x3d080000,0xbc800000,0xbeee0000,0x3e200000,0xbf670000,0x3e8e0000,0xbd780000,0x3e040000,0xbe700000,0xbd280000,0x3ed30000
    dw 0xbee60000,0x3cf00000,0xbc600000,0xbefb0000,0x3e200000,0xbf6f0000,0x3ea90000,0xbd8c0000,0x3e0c0000,0xbe870000,0xbcf00000,0x3edc0000
    dw 0xbee80000,0x3ce00000,0xbc400000,0xbf030000,0x3e200000,0xbf770000,0x3ec20000,0xbd980000,0x3e120000,0xbe940000,0xbc900000,0x3ee50000
    dw 0xbeea0000,0x3cc00000,0xbc200000,0xbf080000,0x3e220000,0xbf7f0000,0x3ed80000,0xbda40000,0x3e160000,0xbea00000,0xbc000000,0x3eee0000
    dw 0xbeec0000,0x3cb00000,0xbc200000,0xbf0b8000,0x3e220000,0xbf830000,0x3eea0000,0xbdac0000,0x3e180000,0xbea90000,0x3b000000,0x3ef70000
    dw 0xbeee0000,0x3c900000,0xbc000000,0xbf0e0000,0x3e240000,0xbf868000,0x3ef60000,0xbdb00000,0x3e180000,0xbeb00000,0x3c000000,0x3f008000
    dw 0xbef10000,0x3c600000,0xbbc00000,0xbf0e8000,0x3e260000,0xbf898000,0x3efc0000,0xbdb00000,0x3e160000,0xbeb50000,0x3c600000,0x3f060000
    dw 0xbef30000,0x3c200000,0xbb800000,0xbf0e0000,0x3e2a0000,0xbf8c8000,0x3efd0000,0xbdac0000,0x3e100000,0xbeb60000,0x3c600000,0x3f0b0000
    dw 0xbef60000,0x3bc00000,0xbb000000,0xbf0b8000,0x3e2e0000,0xbf8ec000,0x3ef80000,0xbda00000,0x3e0a0000,0xbeb50000,0x3c400000,0x3f108000
    dw 0xbef80000,0x00000000,0x00000000,0xbf080000,0x3e300000,0xbf910000,0x3eed0000,0xbd940000,0x3e000000,0xbeb20000,0x3bc00000,0x3f160000
    dw 0xbefb0000,0xbb800000,0x3b000000,0xbf028000,0x3e340000,0xbf928000,0x3edd0000,0xbd800000,0x3de80000,0xbead0000,0xbb000000,0x3f1b8000
    dw 0xbefd0000,0xbc000000,0x3b800000,0xbef90000,0x3e380000,0xbf93c000,0x3ec80000,0xbd580000,0x3dd00000,0xbea50000,0xbc800000,0x3f208000
    dw 0xbeff0000,0xbc400000,0x3bc00000,0xbeea0000,0x3e3c0000,0xbf94c000,0x3eb00000,0xbd300000,0x3db00000,0xbe9d0000,0xbcf00000,0x3f250000
    dw 0xbf008000,0xbc800000,0x3c000000,0xbedb0000,0x3e400000,0xbf950000,0x3e950000,0xbd080000,0x3d900000,0xbe940000,0xbd400000,0x3f298000
    dw 0xbf020000,0xbca00000,0x3c200000,0xbeca0000,0x3e420000,0xbf954000,0x3e720000,0xbcc00000,0x3d580000,0xbe8a0000,0xbd880000,0x3f2d8000
    dw 0xbf028000,0xbcc00000,0x3c200000,0xbeba0000,0x3e460000,0xbf950000,0x3e3a0000,0xbc800000,0x3d080000,0xbe800000,0xbdb00000,0x3f308000
    dw 0xbf038000,0xbcd00000,0x3c400000,0xbeab0000,0x3e480000,0xbf944000,0x3e040000,0xbc000000,0x3c800000,0xbe6c0000,0xbdd40000,0x3f330000
    dw 0xbf048000,0xbcf00000,0x3c600000,0xbe9d0000,0x3e4a0000,0xbf934000,0x3da40000,0xbb000000,0xbb800000,0xbe5c0000,0xbdf80000,0x3f350000
    dw 0xbf050000,0xbd000000,0x3c800000,0xbe900000,0x3e4a0000,0xbf920000,0x3d200000,0x3b800000,0xbcb00000,0xbe4c0000,0xbe0c0000,0x3f360000
    dw 0xbf058000,0xbd080000,0x3c800000,0xbe870000,0x3e4c0000,0xbf908000,0x3c000000,0x3c000000,0xbd180000,0xbe400000,0xbe160000,0x3f368000
    dw 0xbf060000,0xbd100000,0x3c900000,0xbe800000,0x3e4c0000,0xbf8f0000,0xbc800000,0x3c400000,0xbd500000,0xbe360000,0xbe1e0000,0x3f360000
    dw 0xbf060000,0xbd180000,0x3ca00000,0xbe780000,0x3e4c0000,0xbf8d0000,0xbcd00000,0x3c600000,0xbd780000,0xbe300000,0xbe220000,0x3f358000
    dw 0xbf068000,0xbd180000,0x3ca00000,0xbe780000,0x3e4c0000,0xbf8b0000,0xbcc00000,0x3c900000,0xbd900000,0xbe2e0000,0xbe220000,0x3f340000
    dw 0xbf068000,0xbd200000,0x3ca00000,0xbe7e0000,0x3e4a0000,0xbf88c000,0xbc200000,0x3ca00000,0xbd9c0000,0xbe300000,0xbe1c0000,0x3f318000
    dw 0xbf068000,0xbd200000,0x3ca00000,0xbe850000,0x3e4a0000,0xbf868000,0x3c600000,0x3cb00000,0xbda40000,0xbe360000,0xbe140000,0x3f2f0000
    dw 0xbf060000,0xbd200000,0x3ca00000,0xbe8e0000,0x3e480000,0xbf840000,0x3d480000,0x3cc00000,0xbda40000,0xbe400000,0xbe060000,0x3f2b8000
    dw 0xbf058000,0xbd180000,0x3ca00000,0xbe990000,0x3e480000,0xbf818000,0x3dc00000,0x3cd00000,0xbda00000,0xbe4c0000,0xbdf00000,0x3f278000
    dw 0xbf050000,0xbd180000,0x3ca00000,0xbea70000,0x3e460000,0xbf7d8000,0x3e140000,0x3cd00000,0xbd980000,0xbe5c0000,0xbdcc0000,0x3f230000
    dw 0xbf048000,0xbd100000,0x3ca00000,0xbeb60000,0x3e440000,0xbf788000,0x3e4c0000,0x3cd00000,0xbd8c0000,0xbe6c0000,0xbda80000,0x3f1e0000
    dw 0xbf040000,0xbd080000,0x3c900000,0xbec60000,0x3e400000,0xbf730000,0x3e840000,0x3cd00000,0xbd800000,0xbe800000,0xbd800000,0x3f180000
    scope pull_main_: {
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        jal actor_
        lli a1,Action.GrabPull
        beqz v0,_end
        nop
        sw v0,0x1C(sp)
        lw a0,0x840(v0)
        jal pair_
        nop
        beqz v0,_abort
        nop
        jal 0x80149EC0 // native pull completion, held wait and victim goto-wait flag
        lw a0,0x18(sp)
        b _end
        nop
        _abort:
        lw a1,0x1C(sp)
        jal abort_actor_
        lw a0,0x18(sp)
        _end:
        lw ra,0x14(sp)
        jr ra
        addiu sp,sp,0x20
    }
    scope wait_interrupt_: {
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        jal actor_
        lli a1,Action.GrabWait
        beqz v0,_end
        nop
        sw v0,0x1C(sp)
        lw a0,0x840(v0)
        jal pair_
        nop
        beqz v0,_abort
        nop
        jal 0x80149FCC // actual native wait timer and ordinary F/B input selection
        lw a0,0x18(sp)
        lw a0,0x18(sp)
        jal actor_token_
        lw a1,0x1C(sp)
        beqz v0,_end
        nop
        jal install_victim_
        lw a0,0x840(v0)
        b _end
        nop
        _abort:
        lw a1,0x1C(sp)
        jal abort_actor_
        lw a0,0x18(sp)
        _end:
        lw ra,0x14(sp)
        jr ra
        addiu sp,sp,0x20
    }
    // Consume native flag2 exactly once. Attachment physics is finished and29
    // restored before real damage/release/status code, including terminal clocks.
    scope throw_main_: {
        addiu sp,sp,-0x38
        sw ra,0x30(sp)
        sw a0,0x34(sp)
        lw t0,0x84(a0)
        lw t1,8(t0)
        lli t2,Character.id.GYARADOS
        bne t1,t2,_end
        nop
        lw t1,0x24(t0)
        addiu t1,t1,-Action.ThrowF
        sltiu t1,t1,2
        beqz t1,_end
        nop
        sw t0,0x24(sp) // original actor-FP token, never replace with a later owner
        jal throw_clock_
        nop
        sw v0,0x1C(sp)
        lw a0,0x34(sp)
        lw t0,0x84(a0)
        lw t1,0x840(t0)
        beqz t1,_no_victim
        nop
        jal pair_
        or a0,t1,r0
        beqz v0,_abort
        nop
        lw t0,0x184(v0)
        beqz t0,_native
        nop
        sw t0,0x28(sp)
        sw a0,0x2C(sp)
        // Native flag1 is unused by our scripts; retain its exact optional flip
        // before deriving the same native release direction.
        lw t0,0x180(v0)
        beqz t0,_physics
        nop
        sw r0,0x180(v0)
        lw t0,0x44(v0)
        subu t0,r0,t0
        sw t0,0x44(v0)
        lwc1 f4,0x60(v0)
        neg.s f4,f4
        swc1 f4,0x60(v0)
        _physics:
        jal victim_physics_
        nop
        lw a0,0x2C(sp)
        jal pair_ // synchronous service must still leave the exact pair owned
        nop
        beqz v0,_abort
        nop
        lw t0,0x24(sp)
        bne v0,t0,_end // a new same-kind FP is also a replacement, not our token
        nop
        lw t0,0x28(sp)
        lli t1,1
        lw a1,0x44(v0)
        bne t0,t1,_direction
        nop
        subu a1,r0,a1
        _direction:
        lw a2,0x24(v0)
        addiu a2,a2,-Action.ThrowB
        sltiu a2,a2,1
        lli a3,1
        jal 0x8014AFD0 // actual native thrown damage, stale/anger, credit and release
        nop
        lw a0,0x34(sp)
        jal actor_token_
        lw a1,0x24(sp)
        beqz v0,_end
        nop
        or t0,v0,r0
        sw r0,0x184(t0)
        sw r0,0x840(t0)
        or a0,t0,r0
        jal 0x800E8098 // native capture-immunity cleanup, not armor
        or a1,r0,r0
        b _native
        nop
        _no_victim:
        lw t1,0x184(t0)
        bnez t1,_abort // real native takeover may clear catch without changing old status
        nop
        _native:
        lw a0,0x34(sp)
        jal actor_token_
        lw a1,0x24(sp)
        beqz v0,_end
        nop
        lw t0,0x1C(sp)
        bltz t0,_end // no release event at initial0: valid startup
        nop
        bnez t0,_finish
        nop
        jal 0x8014A0C0 // native flag/animation exit with release already consumed
        lw a0,0x34(sp)
        b _end
        nop
        _finish:
        lw a0,0x34(sp)
        lw t0,0x84(a0)
        lw t0,0x840(t0)
        beqz t0,_wait
        nop
        jal 0x8014AF2C // true native no-damage pair separation if event never arrived
        nop
        b _end
        nop
        _wait:
        jal 0x800DEE54
        nop
        b _end
        nop
        _abort:
        lw a1,0x24(sp)
        jal abort_actor_
        lw a0,0x34(sp)
        _end:
        lw ra,0x30(sp)
        jr ra
        addiu sp,sp,0x38
    }
    // v0=-1 initial0,0 active,1 finite/terminal. Only our current throw calls it.
    scope throw_clock_: {
        lw t0,0x84(a0)
        lwc1 f4,0x78(a0)
        mtc1 r0,f6
        c.lt.s f4,f6
        nop
        bc1t _ended
        nop
        c.eq.s f4,f6
        nop
        bc1f _positive
        nop
        lw t1,0x17C(t0)
        bnez t1,_ended
        nop
        jr ra
        addiu v0,r0,-1
        _positive:
        lli t1,1
        sw t1,0x17C(t0)
        lw t1,0x24(t0)
        lli t2,Action.ThrowF
        lui t3,0x4230 // authored forward throw44
        beq t1,t2,_compare
        nop
        lui t3,0x4240 // authored back throw48
        _compare:
        mtc1 t3,f6
        c.le.s f6,f4
        nop
        bc1t _ended
        nop
        jr ra
        or v0,r0,r0
        _ended:
        jr ra
        lli v0,1
    }
    // a0=original GObj,a1=original FP token. No writes or native calls on loss.
    scope actor_token_: {
        lw t0,0x84(a0)
        bne t0,a1,_no
        nop
        lw t0,4(a1)
        bne t0,a0,_no
        nop
        lw t0,8(a1)
        lli t1,Character.id.GYARADOS
        bne t0,t1,_no
        nop
        lw t0,0x24(a1)
        addiu t0,t0,-Action.GrabPull
        sltiu t0,t0,4
        beqz t0,_no
        nop
        jr ra
        or v0,a1,r0
        _no:
        jr ra
        or v0,r0,r0
    }
    // Only this actor's stale latch/link is cleared. Never release a victim now
    // owned by another captor; native takeover/death/map already handles it.
    scope abort_actor_: {
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw a0,0x18(sp)
        sw a1,0x1C(sp)
        jal actor_token_
        nop
        beqz v0,_end
        nop
        or a0,v0,r0
        sw r0,0x184(a0)
        sw r0,0x840(a0)
        jal 0x800E8098
        or a1,r0,r0
        lw a0,0x18(sp)
        jal actor_token_
        lw a1,0x1C(sp)
        beqz v0,_end
        nop
        jal 0x800DEE54
        lw a0,0x18(sp)
        _end:
        lw ra,0x14(sp)
        jr ra
        addiu sp,sp,0x20
    }
}
Character.edit_action_parameters(GYARADOS,Action.Grab,File.GYARADOS_ANIM_GRAB,GyaradosGrabsData.grab,0x10000001)
Character.edit_action_parameters(GYARADOS,Action.GrabPull,File.GYARADOS_ANIM_GRAB_PULL,GyaradosGrabsData.grab_pull,0x10000001)
Character.edit_action_parameters(GYARADOS,Action.ThrowF,File.GYARADOS_ANIM_THROW_F,GyaradosGrabsData.throw_f,0x10000001)
Character.edit_action_parameters(GYARADOS,Action.ThrowB,File.GYARADOS_ANIM_THROW_B,GyaradosGrabsData.throw_b,0x10000001)

Character.table_patch_start(on_action_changed,Character.id.GYARADOS,4)
dw GyaradosCoats.changed_
OS.patch_end()

include "./GyaradosCoats.asm"
