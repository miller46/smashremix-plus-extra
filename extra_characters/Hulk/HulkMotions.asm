// Original in-place Hulk acting on the unchanged native movement clocks.
// command=-1 retains inherited slope/footstep/Turn events; no callback or physics edit.
Character.edit_action_parameters(HULK,0xA,File.HULK_ANIM_IDLE,-1,0x1)
Character.edit_action_parameters(HULK,0xB,File.HULK_ANIM_WALK_SLOW,-1,0x1)
Character.edit_action_parameters(HULK,0xC,File.HULK_ANIM_WALK_MEDIUM,-1,0x1)
Character.edit_action_parameters(HULK,0xD,File.HULK_ANIM_WALK_FAST,-1,0x1)
Character.edit_action_parameters(HULK,0xF,File.HULK_ANIM_DASH,-1,0x1)
Character.edit_action_parameters(HULK,0x10,File.HULK_ANIM_RUN,-1,0x1)
Character.edit_action_parameters(HULK,0x11,File.HULK_ANIM_RUN_BRAKE,-1,0x1)
Character.edit_action_parameters(HULK,0x12,File.HULK_ANIM_TURN,-1,0x1)
