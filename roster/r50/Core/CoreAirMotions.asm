// Original Core air/turn body acting; native inputs, events and callbacks stay unchanged.
// command=-1 retains EACH native event offset, including both shared jump-squat routes.
// Mixed hidden-root trees are measured [1or2,4..28]; original programs are copied RAW.
Character.edit_action_parameters(CORE,0x13,File.CORE_ANIM_RUN_TURN,-1,0x40000001)
Character.edit_action_parameters(CORE,0x14,File.CORE_ANIM_JUMP_SQUAT,-1,0x00000001)
Character.edit_action_parameters(CORE,0x15,File.CORE_ANIM_JUMP_SQUAT,-1,0x00000001)
Character.edit_action_parameters(CORE,0x16,File.CORE_ANIM_JUMP_F,-1,0x00000001)
Character.edit_action_parameters(CORE,0x17,File.CORE_ANIM_JUMP_B,-1,0x80000001)
Character.edit_action_parameters(CORE,0x18,File.CORE_ANIM_AIR_JUMP_F,-1,0x00000001)
Character.edit_action_parameters(CORE,0x19,File.CORE_ANIM_AIR_JUMP_B,-1,0x80000001)
Character.edit_action_parameters(CORE,0x1A,File.CORE_ANIM_FALL,-1,0x00000001)
Character.edit_action_parameters(CORE,0x1B,File.CORE_ANIM_FALL_AERIAL,-1,0x00000001)
Character.edit_action_parameters(CORE,0x1F,File.CORE_ANIM_LANDING_LIGHT,-1,0x00000001)
Character.edit_action_parameters(CORE,0x20,File.CORE_ANIM_LANDING_HEAVY,-1,0x00000001)
