include "./grabs_data.asm"
// UNINSTALLED DrMundo candidate: qualified common-grab ABI adapted to classic LEFT palm.
// Position follows actual free LEFT-hand10; orientation remains genuine helper29.
// Character-only common grab callbacks. Profile/hidden29 contract stays exact.
// Only native victim physics runs with a temporary left-palm attachment; all
// release/status/death/terrain loaders see the genuine original helper29.
scope DrMundoGrabs {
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
        // Measured actual261face palm center in unscaled hand-local units.
        // The native joint point applies actor TopN/default/optional Size once.
        lui t1,0x428C //70.0
        sw t1,0x110(t0)
        lui t1,0xC180 //-16.0
        sw t1,0x114(t0)
        lui t1,0xC130 //-11.0
        sw t1,0x118(t0)
        addiu a1,t0,0x110
        jal 0x800EDF24 // actual left10 measured palm-local point ->world translation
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
        lli t3,Character.id.DRMUNDO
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
        lli t1,Character.id.DRMUNDO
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
        lli t1,Character.id.DRMUNDO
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
        lli t1,Character.id.DRMUNDO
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
        lli t1,Character.id.DRMUNDO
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
    // head and the cleaver arm. Never write to the palm or victim.
    scope inspect_: {
        lw t0,0x84(a0)
        beqz t0,_end
        nop
        lw t1,4(t0)
        bne t1,a0,_end
        nop
        lw t1,8(t0)
        lli t2,Character.id.DRMUNDO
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
    dw 0xBEAD0000,0x3F7F0000,0xBEA60000,0xBFD7C000,0x3F914000,0xBE620000,0x3EC30000,0xBC000000,0xBF268000,0x3ED40000,0xBE000000,0xBEAC0000
    dw 0xBEB30000,0x3F7F8000,0xBEB60000,0xBFD78000,0x3F908000,0xBE640000,0x3EC50000,0x00000000,0xBF288000,0x3ED30000,0xBDFC0000,0xBEA80000
    dw 0xBEC20000,0x3F800000,0xBEE00000,0xBFD64000,0x3F8E0000,0xBE6C0000,0x3ECB0000,0x3C900000,0xBF2E8000,0x3ED00000,0xBDF40000,0xBE9D0000
    dw 0xBED90000,0x3F800000,0xBF0D8000,0xBFD48000,0x3F8AC000,0xBE780000,0x3ED30000,0x3D300000,0xBF360000,0x3ECB0000,0xBDE80000,0xBE8D0000
    dw 0xBEF30000,0x3F7D0000,0xBF2F0000,0xBFD28000,0x3F870000,0xBE820000,0x3EDC0000,0x3D940000,0xBF3F0000,0x3EC50000,0xBDD80000,0xBE780000
    dw 0xBF058000,0x3F788000,0xBF4E8000,0xBFD08000,0x3F830000,0xBE890000,0x3EE40000,0x3DD40000,0xBF480000,0x3EBE0000,0xBDCC0000,0xBE540000
    dw 0xBF0E0000,0x3F728000,0xBF688000,0xBFCEC000,0x3F7F8000,0xBE8F0000,0x3EEB0000,0x3E040000,0xBF4F8000,0x3EB70000,0xBDBC0000,0xBE360000
    dw 0xBF130000,0x3F6D8000,0xBF798000,0xBFCD8000,0x3F7B0000,0xBE930000,0x3EF00000,0x3E180000,0xBF550000,0x3EB20000,0xBDB40000,0xBE220000
    dw 0xBF150000,0x3F6B8000,0xBF7F8000,0xBFCD4000,0x3F790000,0xBE950000,0x3EF20000,0x3E200000,0xBF570000,0x3EB00000,0xBDB00000,0xBE1A0000
    dw 0xBF158000,0x3F6D0000,0xBF7D8000,0xBFCD4000,0x3F790000,0xBE950000,0x3EF20000,0x3E200000,0xBF570000,0x3EB00000,0xBDB00000,0xBE1A0000
    dw 0xBF158000,0x3F710000,0xBF778000,0xBFCD4000,0x3F790000,0xBE950000,0x3EF20000,0x3E200000,0xBF570000,0x3EB00000,0xBDB00000,0xBE1A0000
    dw 0xBF150000,0x3F778000,0xBF6E0000,0xBFCD4000,0x3F790000,0xBE950000,0x3EF20000,0x3E200000,0xBF570000,0x3EB00000,0xBDB00000,0xBE1A0000
    dw 0xBF118000,0x3F7E8000,0xBF620000,0xBFCD4000,0x3F790000,0xBE950000,0x3EF20000,0x3E200000,0xBF570000,0x3EB00000,0xBDB00000,0xBE1A0000
    dw 0xBF0A8000,0x3F82C000,0xBF540000,0xBFCD4000,0x3F790000,0xBE950000,0x3EF20000,0x3E200000,0xBF570000,0x3EB00000,0xBDB00000,0xBE1A0000
    dw 0xBF040000,0x3F894000,0xBF470000,0xBFCEC000,0x3F7D0000,0xBE950000,0x3EF60000,0x3E2C0000,0xBF5B0000,0x3EAB0000,0xBDA40000,0xBE280000
    dw 0xBF000000,0x3F948000,0xBF3B0000,0xBFD30000,0x3F838000,0xBE950000,0x3F010000,0x3E4E0000,0xBF658000,0x3E9C0000,0xBD900000,0xBE500000
    dw 0xBEF60000,0x3FA30000,0xBF2E8000,0xBFDA4000,0x3F8A8000,0xBE990000,0x3F090000,0x3E800000,0xBF748000,0x3E860000,0xBD780000,0xBE840000
    dw 0xBED60000,0x3FB40000,0xBF190000,0xBFE40000,0x3F92C000,0xBEA20000,0x3F120000,0x3EA10000,0xBF830000,0x3E5A0000,0xBD700000,0xBEA70000
    dw 0x3E6A0000,0x3FC48000,0x3D800000,0xBFF0C000,0x3F9B4000,0xBEB60000,0x3F1B0000,0x3EC50000,0xBF8C0000,0x3E280000,0xBD840000,0xBECC0000
    dw 0xBF538000,0x3FD74000,0xBF7C8000,0xC0004000,0x3FA30000,0xBED70000,0x3F228000,0x3EEA0000,0xBF948000,0x3DFC0000,0xBDA40000,0xBEED0000
    dw 0xBF398000,0x3FE58000,0xBF628000,0xC0090000,0x3FA90000,0xBF020000,0x3F280000,0x3F068000,0xBF9C0000,0x3DB80000,0xBDCC0000,0xBF040000
    dw 0xBF390000,0x3FF04000,0xBF620000,0xC010C000,0x3FACC000,0xBF188000,0x3F2B8000,0x3F140000,0xBFA1C000,0x3D8C0000,0xBDF80000,0xBF0B8000
    dw 0xBF438000,0x3FF5C000,0xBF6A8000,0xC0142000,0x3FAE0000,0xBF228000,0x3F2D0000,0x3F1B8000,0xBFA50000,0x3D700000,0xBE0A0000,0xBF0B0000
    dw 0xBF828000,0x3FF44000,0xBF8E8000,0xC0140000,0x3FAE0000,0xBF220000,0x3F2D0000,0x3F218000,0xBFA78000,0x3D400000,0xBE1C0000,0xBF008000
    dw 0xBFD10000,0x3FF2C000,0xBFCC8000,0xC013C000,0x3FAE4000,0xBF210000,0x3F2C8000,0x3F288000,0xBFAAC000,0x3CD00000,0xBE380000,0xBEDD0000
    dw 0xC0142000,0x3FFD4000,0xC0078000,0xC0136000,0x3FAE4000,0xBF1F8000,0x3F2C0000,0x3F308000,0xBFAE4000,0xBB800000,0xBE580000,0xBEAE0000
    dw 0xC0314000,0x40082000,0xC01A0000,0xC012C000,0x3FAE4000,0xBF1D0000,0x3F2A8000,0x3F378000,0xBFB1C000,0xBD200000,0xBE760000,0xBE7C0000
    dw 0xC0418000,0x4010A000,0xC0222000,0xC0122000,0x3FAE8000,0xBF1A8000,0x3F290000,0x3F3D0000,0xBFB44000,0xBD940000,0xBE870000,0xBE240000
    dw 0xC0474000,0x40144000,0xC0246000,0xC0116000,0x3FAE8000,0xBF178000,0x3F280000,0x3F3F0000,0xBFB58000,0xBDC80000,0xBE8D0000,0xBDD00000
    dw 0xC045A000,0x40134000,0xC0262000,0xC00CA000,0x3FAD0000,0xBF080000,0x3F270000,0x3F348000,0xBFB0C000,0xBDA80000,0xBE870000,0xBDB80000
    dw 0xC041C000,0x40110000,0xC02A8000,0xC0038000,0x3FA88000,0xBEDC0000,0x3F240000,0x3F198000,0xBFA48000,0xBC600000,0xBE620000,0xBE000000
    dw 0xC03D4000,0x400E2000,0xC0314000,0xBFF50000,0x3FA18000,0xBEAF0000,0x3F1C8000,0x3EEA0000,0xBF940000,0x3DB80000,0xBE260000,0xBE3E0000
    dw 0xC0396000,0x400B6000,0xC0396000,0xBFE6C000,0x3F998000,0xBE930000,0x3F0F8000,0x3E9D0000,0xBF818000,0x3E540000,0xBDD40000,0xBE830000
    dw 0xC036C000,0x40096000,0xC041A000,0xBFDC8000,0x3F91C000,0xBE840000,0x3EFE0000,0x3E300000,0xBF5F0000,0x3EA20000,0xBD600000,0xBEA50000
    dw 0xC0356000,0x40082000,0xC0482000,0xBFD64000,0x3F8C0000,0xBE7E0000,0x3EDF0000,0x3D940000,0xBF408000,0x3ECC0000,0xBCC00000,0xBEBF0000
    dw 0xC0350000,0x4007C000,0xC04AC000,0xBFD40000,0x3F89C000,0xBE7A0000,0x3ECC0000,0x3CB00000,0xBF300000,0x3EDE0000,0xBCA00000,0xBECC0000
    dw 0xC0386000,0x4007C000,0xC04A0000,0xBFD44000,0x3F8A8000,0xBE780000,0x3EC60000,0x3B800000,0xBF2A0000,0x3EDE0000,0xBD180000,0xBECB0000
    dw 0xC040C000,0x4007C000,0xC0484000,0xBFD54000,0x3F8C8000,0xBE720000,0x3EC30000,0xBBC00000,0xBF270000,0x3EDC0000,0xBD840000,0xBEC30000
    dw 0xC04AA000,0x4007C000,0xC0460000,0xBFD68000,0x3F8E8000,0xBE6A0000,0x3EC20000,0xBC000000,0xBF260000,0x3ED90000,0xBDBC0000,0xBEB90000
    dw 0xC052E000,0x4007E000,0xC0444000,0xBFD78000,0x3F908000,0xBE640000,0x3EC20000,0xBC000000,0xBF268000,0x3ED60000,0xBDEC0000,0xBEB00000
    dw 0xC0566000,0x4007E000,0xC0438000,0xBFD7C000,0x3F914000,0xBE620000,0x3EC30000,0xBC000000,0xBF268000,0x3ED40000,0xBE000000,0xBEAC0000
    dw 0xC0538000,0x4007E000,0xC043E000,0xBFD78000,0x3F908000,0xBE640000,0x3EC40000,0xBB800000,0xBF278000,0x3ED60000,0xBDE80000,0xBEB00000
    dw 0xC04CC000,0x4007E000,0xC0452000,0xBFD68000,0x3F8E8000,0xBE6A0000,0x3EC60000,0x3B800000,0xBF2A0000,0x3ED90000,0xBDB40000,0xBEB70000
    dw 0xC044E000,0x4007C000,0xC046E000,0xBFD54000,0x3F8C8000,0xBE720000,0x3EC90000,0x3C400000,0xBF2C8000,0x3EDB0000,0xBD680000,0xBEC10000
    dw 0xC03EE000,0x4007C000,0xC048C000,0xBFD44000,0x3F8A8000,0xBE780000,0x3ECB0000,0x3CA00000,0xBF2F0000,0x3EDD0000,0xBCF00000,0xBEC90000
    dw 0xC03D4000,0x4007C000,0xC04AC000,0xBFD40000,0x3F89C000,0xBE7A0000,0x3ECC0000,0x3CB00000,0xBF300000,0x3EDE0000,0xBCA00000,0xBECC0000
    dw 0xC0406000,0x40092000,0xC04D2000,0xBFD44000,0x3F8A4000,0xBE7A0000,0x3ECC0000,0x3CA00000,0xBF2F8000,0x3EDD0000,0xBCD00000,0xBECA0000
    dw 0xC0458000,0x400C8000,0xC04FE000,0xBFD4C000,0x3F8B4000,0xBE760000,0x3ECB0000,0x3C800000,0xBF2E0000,0x3EDD0000,0xBD280000,0xBEC60000
    dw 0xC04B4000,0x40114000,0xC0524000,0xBFD58000,0x3F8CC000,0xBE700000,0x3EC90000,0x3C200000,0xBF2C0000,0x3EDB0000,0xBD780000,0xBEBF0000
    dw 0xC050A000,0x40164000,0xC0544000,0xBFD64000,0x3F8E4000,0xBE6C0000,0x3EC70000,0x3B800000,0xBF2A0000,0x3ED90000,0xBDAC0000,0xBEB90000
    dw 0xC0554000,0x401AE000,0xC055C000,0xBFD70000,0x3F8FC000,0xBE660000,0x3EC50000,0xBB000000,0xBF288000,0x3ED70000,0xBDD40000,0xBEB30000
    dw 0xC0586000,0x401E4000,0xC056A000,0xBFD7C000,0x3F90C000,0xBE620000,0x3EC30000,0xBBC00000,0xBF270000,0x3ED50000,0xBDF40000,0xBEAE0000
    dw 0xC0598000,0x401FA000,0xC0570000,0xBFD7C000,0x3F914000,0xBE620000,0x3EC30000,0xBC000000,0xBF268000,0x3ED40000,0xBE000000,0xBEAC0000
    dw 0xC059A000,0x401EA000,0xC0572000,0xBFD7C000,0x3F914000,0xBE620000,0x3EC30000,0xBC000000,0xBF268000,0x3ED40000,0xBE000000,0xBEAC0000
    dw 0xC059E000,0x401C2000,0xC057A000,0xBFD7C000,0x3F914000,0xBE620000,0x3EC30000,0xBC000000,0xBF268000,0x3ED40000,0xBE000000,0xBEAC0000
    dw 0xC05A8000,0x40188000,0xC0586000,0xBFD7C000,0x3F914000,0xBE620000,0x3EC30000,0xBC000000,0xBF268000,0x3ED40000,0xBE000000,0xBEAC0000
    dw 0xC05B4000,0x40146000,0xC0598000,0xBFD7C000,0x3F914000,0xBE620000,0x3EC30000,0xBC000000,0xBF268000,0x3ED40000,0xBE000000,0xBEAC0000
    dw 0xC05C4000,0x40106000,0xC05AC000,0xBFD7C000,0x3F914000,0xBE620000,0x3EC30000,0xBC000000,0xBF268000,0x3ED40000,0xBE000000,0xBEAC0000
    dw 0xC05D6000,0x400CC000,0xC05C4000,0xBFD7C000,0x3F914000,0xBE620000,0x3EC30000,0xBC000000,0xBF268000,0x3ED40000,0xBE000000,0xBEAC0000
    dw 0xC05E4000,0x400A4000,0xC05D6000,0xBFD7C000,0x3F914000,0xBE620000,0x3EC30000,0xBC000000,0xBF268000,0x3ED40000,0xBE000000,0xBEAC0000
    dw 0xBEAD0000,0x3F7F0000,0xBEA60000,0xBFD7C000,0x3F914000,0xBE620000,0x3EC30000,0xBC000000,0xBF268000,0x3ED40000,0xBE000000,0xBEAC0000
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
        lli t2,Character.id.DRMUNDO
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
        lli t1,Character.id.DRMUNDO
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
// Fourth native hidden flag explicitly enables existing root29, parent4.
// GrabWait has no descriptor and keeps the pull pose under the four-joint inspection.
Character.edit_action_parameters(DRMUNDO,Action.Grab,File.DRMUNDO_ANIM_GRAB,DrMundoGrabsData.grab,0x10000001)
Character.edit_action_parameters(DRMUNDO,Action.GrabPull,File.DRMUNDO_ANIM_GRAB_PULL,DrMundoGrabsData.grab_pull,0x10000001)
Character.edit_action_parameters(DRMUNDO,Action.ThrowF,File.DRMUNDO_ANIM_THROW_F,DrMundoGrabsData.throw_f,0x10000001)
Character.edit_action_parameters(DRMUNDO,Action.ThrowB,File.DRMUNDO_ANIM_THROW_B,DrMundoGrabsData.throw_b,0x10000001)
// MundoHand.changed_ chains this callback before updating the grip.
