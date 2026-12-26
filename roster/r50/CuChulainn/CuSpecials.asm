// Owned Gae Bulg / mounted charge / rising spear. No inherited Falcon effects.
// All mutable state is four native motion flags; no cached actor/prop pointers.
read32 cu_native_initial, "../../../smashremix/roms/original.z64", 0xAB2B0
scope CuSpecials {
    constant MOUNT_START(0xE6)
    constant MOUNT_AIR_WHIFF(0xE7)
    constant ASCENT_GROUND(0xEB)
    constant ASCENT_AIR(0xEE)
    constant EVENTS(0x17C)
    constant STARTED(0x180)
    constant HURT_ACTIVE(0x184)
    constant UNUSED_FLAG(0x188)
    constant STATUS_CALLBACK(0xA0C)
    constant NATIVE_DISPLAY(0x800F293C)

    scope initial_script_: {
        lw t0, 4(v1)
        lw t1, 0x2C(t0)
        li t2, NATIVE_DISPLAY
        bne t1, t2, _continue
        nop
        li t1, display_
        sw t1, 0x2C(t0)
        _continue:
        j cu_native_initial
        nop
    }
    scope mount_ground_: {
        j initial_
        lli a1, MOUNT_START
    }
    scope mount_air_: {
        j initial_
        lli a1, MOUNT_AIR_WHIFF
    }
    scope ascent_ground_: {
        j ascent_initial_
        lli a1, ASCENT_GROUND
    }
    scope ascent_air_: {
        j ascent_initial_
        lli a1, ASCENT_AIR
    }
    scope initial_: {
        j initial_frame_
        or a2, r0, r0
    }
    scope initial_frame_: {
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.CUCHULAINN
        beq t1, t2, _begin
        nop
        jr ra
        nop
        _begin:
        addiu sp, sp, -0x30
        sw ra, 0x20(sp)
        sw a0, 0x24(sp)
        lui a3, 0x3F80
        jal 0x800E6F24
        sw r0, 0x10(sp)
        lw a0, 0x24(sp)
        lw t0, 0x84(a0)
        sw r0, EVENTS(t0)
        sw r0, STARTED(t0)
        sw r0, HURT_ACTIVE(t0)
        sw r0, UNUSED_FLAG(t0)
        li t1, cleanup_
        sw t1, STATUS_CALLBACK(t0)
        lw ra, 0x20(sp)
        jr ra
        addiu sp, sp, 0x30
    }
    scope ascent_initial_: {
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.CUCHULAINN
        beq t1, t2, _begin
        nop
        jr ra
        nop
        _begin:
        addiu sp, sp, -0x20
        sw ra, 0x14(sp)
        sw a0, 0x18(sp)
        jal initial_
        nop
        lw t0, 0x18(sp)
        lw t0, 0x84(t0)
        lw t1, 0x9C8(t0)
        lw t1, 0x64(t1)
        sb t1, 0x148(t0) // commit remaining jumps until genuine native landing
        lw ra, 0x14(sp)
        jr ra
        addiu sp, sp, 0x20
    }
    scope cleanup_: {
        // Native SetStatus resets modified damage geometry before proc_status.
        // No persistent display changes, armor, collision-box or owner edits.
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.CUCHULAINN
        bne t1, t2, _end
        nop
        sw r0, EVENTS(t0)
        sw r0, STARTED(t0)
        sw r0, HURT_ACTIVE(t0)
        sw r0, UNUSED_FLAG(t0)
        _end:
        jr ra
        nop
    }
    // v0=1 only at real end: initial0 is valid; terminal0 after playback is End.
    // a1 = duration. No state side effects on a stale callback caller.
    scope ended_: {
        lw t0, 0x84(a0)
        lwc1 f4, 0x78(a0)
        mtc1 r0, f6
        c.le.s f4, f6
        nop
        bc1f _positive
        nop
        lw v0, STARTED(t0)
        bnez v0, _end
        nop
        c.lt.s f4, f6
        nop
        bc1f _end
        nop
        jr ra
        lli v0, 1
        _positive:
        lli t1, 1
        sw t1, STARTED(t0)
        mtc1 a1, f6
        cvt.s.w f6, f6
        c.le.s f6, f4
        nop
        bc1f _not
        nop
        jr ra
        lli v0, 1
        _not:
        or v0, r0, r0
        _end:
        jr ra
        nop
    }
    scope ascent_main_: {
        addiu sp, sp, -0x38
        sw ra, 0x30(sp)
        sw a0, 0x34(sp)
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.CUCHULAINN
        bne t1, t2, _end
        nop
        lw t1, 0x24(t0)
        lli t2, ASCENT_GROUND
        beq t1, t2, _active
        lli t2, ASCENT_AIR
        bne t1, t2, _end
        nop
        _active:
        lw t1, EVENTS(t0)
        bnez t1, _duration
        nop
        lwc1 f4, 0x78(a0)
        lli t1, CuMovesData.ASCENT_LAUNCH
        mtc1 t1, f6
        cvt.s.w f6, f6
        c.le.s f6, f4
        nop
        bc1f _duration
        nop
        lli t1, 1
        sw t1, EVENTS(t0)
        jal launch_
        nop
        _duration:
        lw a0, 0x34(sp)
        jal ended_
        lli a1, CuMovesData.ASCENT_DURATION
        beqz v0, _end
        nop
        lw a0, 0x34(sp)
        li t0, CuMovesData.fall_drift
        lw a1, 0(t0)
        or a2, r0, r0
        lli a3, 1
        lli t0, 1
        sw t0, 0x10(sp)
        li t0, CuMovesData.landing_speed
        lw t0, 0(t0)
        sw t0, 0x14(sp)
        jal 0x801438F0
        sw r0, 0x18(sp)
        _end:
        lw ra, 0x30(sp)
        jr ra
        addiu sp, sp, 0x38
    }
    scope launch_: {
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.CUCHULAINN
        bne t1, t2, _return
        nop
        lw t1, 0x24(t0)
        lli t2, ASCENT_GROUND
        beq t1, t2, _begin
        lli t2, ASCENT_AIR
        bne t1, t2, _return
        nop
        _begin:
        addiu sp, sp, -0x20
        sw ra, 0x14(sp)
        sw a0, 0x18(sp)
        lw t0, 0x84(a0)
        lw t1, 0x14C(t0)
        bnez t1, _impulse
        nop
        jal 0x800DEEC8
        or a0, t0, r0
        lw t0, 0x18(sp)
        lw t0, 0x84(t0)
        _impulse:
        li t1, CuMovesData.launch_velocity
        lwc1 f4, 0(t1)
        lwc1 f6, 4(t1)
        lw t2, 0x44(t0)
        mtc1 t2, f8
        cvt.s.w f8, f8
        mul.s f4, f4, f8
        swc1 f4, 0x48(t0)
        swc1 f6, 0x4C(t0)
        // Native SetAir sets jumps_used=1. Commit again AFTER that service,
        // so a grounded ascent launch cannot restore a spare jump on hit.
        lw t0, 0x18(sp)
        lw t0, 0x84(t0)
        lw t1, 0x9C8(t0)
        lw t1, 0x64(t1)
        sb t1, 0x148(t0)
        lw ra, 0x14(sp)
        jr ra
        addiu sp, sp, 0x20
        _return:
        jr ra
        nop
    }
    // Spend the start in a brief gathering pose, even when falling fast.
    // Preserve the rising arc through the sweep, then return to native drift.
    scope ascent_physics_: {
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.CUCHULAINN
        bne t1, t2, _return
        nop
        lw t1, 0x24(t0)
        lli t2, ASCENT_GROUND
        beq t1, t2, _active
        lli t2, ASCENT_AIR
        bne t1, t2, _return
        nop
        _active:
        lw t1, 0x14C(t0)
        bnez t1, _air
        nop
        j 0x800D8BB4
        nop
        _air:
        lw t1, EVENTS(t0)
        bnez t1, _rising
        nop
        sw r0, 0x4C(t0)
        jr ra
        sw r0, 0x48(t0)
        _rising:
        lwc1 f4, 0x78(a0)
        lui t2, 0x41A0 // frame 20
        mtc1 t2, f6
        c.lt.s f4, f6
        nop
        bc1f _drift
        nop
        lwc1 f4, 0x4C(t0)
        lui t2, 0x4080 // lose 4 units of rise per tick
        mtc1 t2, f6
        sub.s f4, f4, f6
        swc1 f4, 0x4C(t0)
        _return:
        jr ra
        nop
        _drift:
        j 0x800D90E0
        nop
    }
    // Expand one existing, grabbable pelvis hurtbox only while the prop exists.
    // Normal vulnerability is retained; native SetStatus owns interruption/KO reset.
    scope show_hurt_: {
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.CUCHULAINN
        bne t1, t2, _return
        nop
        lw t1, 0x24(t0)
        lli t2, MOUNT_START
        beq t1, t2, _begin
        lli t2, Action.CUCHULAINN_MOUNT_RUN
        beq t1, t2, _begin
        lli t2, Action.CUCHULAINN_MOUNT_END
        bne t1, t2, _return
        nop
        _begin:
        addiu sp, sp, -0x20
        sw ra, 0x14(sp)
        sw a0, 0x18(sp)
        lli a1, 5
        li a2, CuMovesData.vehicle_hurt_offset
        li a3, CuMovesData.vehicle_hurt_size
        jal 0x800E8BC8
        nop
        lw t0, 0x18(sp)
        lw t0, 0x84(t0)
        lli t1, 1
        sw t1, HURT_ACTIVE(t0)
        lw ra, 0x14(sp)
        jr ra
        addiu sp, sp, 0x20
        _return:
        jr ra
        nop
    }
    scope mount_main_: {
        addiu sp, sp, -0x30
        sw ra, 0x20(sp)
        sw a0, 0x24(sp)
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.CUCHULAINN
        bne t1, t2, _end
        nop
        lw t1, 0x24(t0)
        sw t1, 0x28(sp)
        lli t2, MOUNT_START
        beq t1, t2, _start
        lli t2, Action.CUCHULAINN_MOUNT_RUN
        beq t1, t2, _run
        lli t2, Action.CUCHULAINN_MOUNT_END
        beq t1, t2, _dismount
        lli t2, Action.CUCHULAINN_MOUNT_END_AIR
        beq t1, t2, _finish_duration
        lli a1, CuMovesData.MOUNT_END_DURATION
        lli t2, MOUNT_AIR_WHIFF
        bne t1, t2, _end
        lli a1, CuMovesData.MOUNT_WHIFF_DURATION
        b _finish_duration
        nop
        _start:
        lwc1 f4, 0x78(a0)
        lli t1, CuMovesData.MOUNT_SHOW
        mtc1 t1, f6
        cvt.s.w f6, f6
        c.le.s f6, f4
        nop
        bc1f _start_duration
        nop
        lw t1, HURT_ACTIVE(t0)
        bnez t1, _start_duration
        nop
        jal terrain_clear_
        or a1, r0, r0 // check support under rider and wall clearance at rest
        beqz v0, _blocked_start
        nop
        jal show_hurt_
        lw a0, 0x24(sp)
        _start_duration:
        lw a0, 0x24(sp)
        jal ended_
        lli a1, CuMovesData.MOUNT_START_DURATION
        beqz v0, _end
        nop
        lw a0, 0x24(sp)
        jal initial_
        lli a1, Action.CUCHULAINN_MOUNT_RUN
        jal show_hurt_
        lw a0, 0x24(sp)
        b _end
        nop
        _run:
        jal ended_
        lli a1, CuMovesData.MOUNT_RUN_DURATION
        beqz v0, _end
        nop
        jal dismount_ground_
        lw a0, 0x24(sp)
        b _end
        nop
        _blocked_start:
        // Failed clearance never displays a clipped prop during dismount.
        lw a0, 0x24(sp)
        lli t1, CuMovesData.MOUNT_HIDE
        mtc1 t1, f4
        cvt.s.w f4, f4
        mfc1 a2, f4
        jal initial_frame_
        lli a1, Action.CUCHULAINN_MOUNT_END
        b _end
        nop
        _dismount:
        lw t1, HURT_ACTIVE(t0)
        beqz t1, _end_duration
        nop
        lwc1 f4, 0x78(a0)
        lli t1, CuMovesData.MOUNT_HIDE
        mtc1 t1, f6
        cvt.s.w f6, f6
        c.le.s f6, f4
        nop
        bc1f _end_duration
        nop
        jal 0x800E8B00
        nop
        lw a0, 0x24(sp)
        lw t0, 0x84(a0)
        sw r0, HURT_ACTIVE(t0)
        _end_duration:
        lli a1, CuMovesData.MOUNT_END_DURATION
        _finish_duration:
        lw a0, 0x24(sp)
        jal ended_
        nop
        beqz v0, _end
        nop
        jal 0x800DEE54
        lw a0, 0x24(sp)
        _end:
        lw ra, 0x20(sp)
        jr ra
        addiu sp, sp, 0x30
    }
    scope dismount_ground_: {
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.CUCHULAINN
        bne t1, t2, _return
        nop
        lw t1, 0x24(t0)
        lli t2, MOUNT_START
        beq t1, t2, _begin
        lli t2, Action.CUCHULAINN_MOUNT_RUN
        bne t1, t2, _return
        nop
        _begin:
        addiu sp, sp, -0x20
        sw ra, 0x14(sp)
        sw a0, 0x18(sp)
        jal initial_
        lli a1, Action.CUCHULAINN_MOUNT_END
        lw a0, 0x18(sp)
        lw t0, 0x84(a0)
        li t1, CuMovesData.dismount_speed
        lw t1, 0(t1)
        sw t1, 0x60(t0)
        jal show_hurt_
        nop
        lw ra, 0x14(sp)
        jr ra
        addiu sp, sp, 0x20
        _return:
        jr ra
        nop
    }
    scope physics_: {
        addiu sp, sp, -0x20
        sw ra, 0x14(sp)
        sw a0, 0x18(sp)
        jal active_special_
        nop
        beqz v0, _end
        nop
        lw a0, 0x18(sp)
        lw t0, 0x84(a0)
        lw t0, 0x14C(t0)
        bnez t0, _air
        nop
        jal 0x800D8BB4
        nop
        b _end
        nop
        _air:
        jal 0x800D90E0
        nop
        _end:
        lw ra, 0x14(sp)
        jr ra
        addiu sp, sp, 0x20
    }
    scope active_special_: {
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.CUCHULAINN
        bne t1, t2, _not
        nop
        lw t1, 0x24(t0)
        lli t2, MOUNT_START
        beq t1, t2, _yes
        lli t2, MOUNT_AIR_WHIFF
        beq t1, t2, _yes
        lli t2, ASCENT_GROUND
        beq t1, t2, _yes
        lli t2, ASCENT_AIR
        beq t1, t2, _yes
        lli t2, Action.CUCHULAINN_MOUNT_RUN
        beq t1, t2, _yes
        lli t2, Action.CUCHULAINN_MOUNT_END
        beq t1, t2, _yes
        lli t2, Action.CUCHULAINN_MOUNT_END_AIR
        beq t1, t2, _yes
        nop
        _not:
        jr ra
        or v0, r0, r0
        _yes:
        jr ra
        lli v0, 1
    }
    scope mount_physics_: {
        addiu sp, sp, -0x28
        sw ra, 0x20(sp)
        sw a0, 0x24(sp)
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.CUCHULAINN
        bne t1, t2, _end
        nop
        lw t1, 0x24(t0)
        lli t2, Action.CUCHULAINN_MOUNT_RUN
        bne t1, t2, _normal
        nop
        lw t1, 0x14C(t0)
        bnez t1, _depart
        nop
        li t1, CuMovesData.charge_speed
        jal terrain_clear_
        lw a1, 0(t1) // f32 bits, added to the probed leading footprint
        beqz v0, _blocked
        nop
        lw a0, 0x24(sp)
        lw t0, 0x84(a0)
        li t1, CuMovesData.charge_speed
        lw t1, 0(t1)
        sw t1, 0x60(t0) // native ground speed is facing-relative; no double lr
        jal 0x800D87D0
        nop
        b _end
        nop
        _blocked:
        jal dismount_ground_
        lw a0, 0x24(sp)
        b _normal
        nop
        _depart:
        jal mount_depart_
        lw a0, 0x24(sp)
        _normal:
        jal physics_
        lw a0, 0x24(sp)
        _end:
        lw ra, 0x20(sp)
        jr ra
        addiu sp, sp, 0x28
    }
    scope ascent_collision_: {
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.CUCHULAINN
        bne t1, t2, _end
        nop
        lw t1, 0x24(t0)
        lli t2, ASCENT_GROUND
        beq t1, t2, _active
        lli t2, ASCENT_AIR
        bne t1, t2, _end
        nop
        _active:
        lw t0, 0x14C(t0)
        bnez t0, _air
        nop
        li a1, depart_
        j 0x800DDDDC
        nop
        _air:
        li a1, ascent_land_
        j 0x800DE80C
        nop
        _end:
        jr ra
        nop
    }
    scope mount_collision_: {
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.CUCHULAINN
        bne t1, t2, _end
        nop
        lw t1, 0x24(t0)
        lli t2, MOUNT_START
        beq t1, t2, _ground
        lli t2, Action.CUCHULAINN_MOUNT_RUN
        beq t1, t2, _ground
        lli t2, Action.CUCHULAINN_MOUNT_END
        beq t1, t2, _ground
        lli t2, MOUNT_AIR_WHIFF
        beq t1, t2, _air
        lli t2, Action.CUCHULAINN_MOUNT_END_AIR
        bne t1, t2, _end // stale collision callback cannot resurrect a prop
        nop
        _air:
        li a1, land_
        j 0x800DE6E4
        nop
        _ground:
        li a1, mount_depart_
        j 0x800DDDDC
        nop
        _end:
        jr ra
        nop
    }
    scope depart_: {
        lw a0, 0x84(a0)
        j 0x800DEEC8
        nop
    }
    scope land_: {
        lw a0, 0x84(a0)
        j 0x800DEE98
        nop
    }
    scope mount_depart_: {
        lw t0, 0x84(a0)
        lw t1, 8(t0)
        lli t2, Character.id.CUCHULAINN
        bne t1, t2, _return
        nop
        lw t1, 0x24(t0)
        lli t2, MOUNT_START
        beq t1, t2, _begin
        lli t2, Action.CUCHULAINN_MOUNT_RUN
        beq t1, t2, _begin
        lli t2, Action.CUCHULAINN_MOUNT_END
        bne t1, t2, _return
        nop
        _begin:
        addiu sp, sp, -0x20
        sw ra, 0x14(sp)
        sw a0, 0x18(sp)
        jal 0x800DEEC8
        lw a0, 0x84(a0)
        lw a0, 0x18(sp)
        jal initial_
        lli a1, Action.CUCHULAINN_MOUNT_END_AIR
        lw a0, 0x18(sp)
        lw t0, 0x84(a0)
        li t1, CuMovesData.dismount_speed
        lwc1 f4, 0(t1)
        lw t1, 0x44(t0)
        mtc1 t1, f6
        cvt.s.w f6, f6
        mul.s f4, f4, f6
        swc1 f4, 0x48(t0)
        lw ra, 0x14(sp)
        jr ra
        addiu sp, sp, 0x20
        _return:
        jr ra
        nop
    }
    scope ascent_land_: {
        addiu sp, sp, -0x28
        sw ra, 0x20(sp)
        sw a0, 0x24(sp)
        jal 0x800DEE98
        lw a0, 0x84(a0)
        lw a0, 0x24(sp)
        lli a1, 0x3B
        or a2, r0, r0
        li t0, CuMovesData.landing_speed
        lw a3, 0(t0)
        jal 0x800E6F24
        sw r0, 0x10(sp)
        lw ra, 0x20(sp)
        jr ra
        addiu sp, sp, 0x28
    }
}
