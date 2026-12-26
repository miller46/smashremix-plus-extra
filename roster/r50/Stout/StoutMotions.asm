// Original in-place Stout acting on the unchanged native movement clocks.
// command=-1 retains inherited slope/footstep/Turn events; no callback or physics edit.
Character.edit_action_parameters(STOUT,0xA,File.STOUT_ANIM_IDLE,-1,0x1)
Character.edit_action_parameters(STOUT,0xB,File.STOUT_ANIM_WALK_SLOW,-1,0x1)
Character.edit_action_parameters(STOUT,0xC,File.STOUT_ANIM_WALK_MEDIUM,-1,0x1)
Character.edit_action_parameters(STOUT,0xD,File.STOUT_ANIM_WALK_FAST,-1,0x1)
Character.edit_action_parameters(STOUT,0xF,File.STOUT_ANIM_DASH,-1,0x1)
Character.edit_action_parameters(STOUT,0x10,File.STOUT_ANIM_RUN,-1,0x1)
Character.edit_action_parameters(STOUT,0x11,File.STOUT_ANIM_RUN_BRAKE,-1,0x1)
Character.edit_action_parameters(STOUT,0x12,File.STOUT_ANIM_TURN,-1,0x1)
