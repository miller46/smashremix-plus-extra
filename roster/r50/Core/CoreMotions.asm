// Original in-place Core acting on the unchanged native movement clocks.
// command=-1 retains inherited slope/footstep/Turn events; no callback or physics edit.
Character.edit_action_parameters(CORE,0xA,File.CORE_ANIM_IDLE,-1,0x1)
Character.edit_action_parameters(CORE,0xB,File.CORE_ANIM_WALK_SLOW,-1,0x1)
Character.edit_action_parameters(CORE,0xC,File.CORE_ANIM_WALK_MEDIUM,-1,0x1)
Character.edit_action_parameters(CORE,0xD,File.CORE_ANIM_WALK_FAST,-1,0x1)
Character.edit_action_parameters(CORE,0xF,File.CORE_ANIM_DASH,-1,0x1)
Character.edit_action_parameters(CORE,0x10,File.CORE_ANIM_RUN,-1,0x1)
Character.edit_action_parameters(CORE,0x11,File.CORE_ANIM_RUN_BRAKE,-1,0x1)
Character.edit_action_parameters(CORE,0x12,File.CORE_ANIM_TURN,-1,0x1)
