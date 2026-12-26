// Original in-place Tall acting on the unchanged native movement clocks.
// command=-1 retains inherited slope/footstep/Turn events; no callback or physics edit.
Character.edit_action_parameters(TALL,0xA,File.TALL_ANIM_IDLE,-1,0x1)
Character.edit_action_parameters(TALL,0xB,File.TALL_ANIM_WALK_SLOW,-1,0x1)
Character.edit_action_parameters(TALL,0xC,File.TALL_ANIM_WALK_MEDIUM,-1,0x1)
Character.edit_action_parameters(TALL,0xD,File.TALL_ANIM_WALK_FAST,-1,0x1)
Character.edit_action_parameters(TALL,0xF,File.TALL_ANIM_DASH,-1,0x1)
Character.edit_action_parameters(TALL,0x10,File.TALL_ANIM_RUN,-1,0x1)
Character.edit_action_parameters(TALL,0x11,File.TALL_ANIM_RUN_BRAKE,-1,0x1)
Character.edit_action_parameters(TALL,0x12,File.TALL_ANIM_TURN,-1,0x1)
