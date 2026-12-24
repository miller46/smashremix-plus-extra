// Original in-place Humanoid acting on the unchanged native movement clocks.
// command=-1 retains inherited slope/footstep/Turn events; no callback or physics edit.
Character.edit_action_parameters(HUMANOID,0xA,File.HUMANOID_ANIM_IDLE,-1,0x1)
Character.edit_action_parameters(HUMANOID,0xB,File.HUMANOID_ANIM_WALK_SLOW,-1,0x1)
Character.edit_action_parameters(HUMANOID,0xC,File.HUMANOID_ANIM_WALK_MEDIUM,-1,0x1)
Character.edit_action_parameters(HUMANOID,0xD,File.HUMANOID_ANIM_WALK_FAST,-1,0x1)
Character.edit_action_parameters(HUMANOID,0xF,File.HUMANOID_ANIM_DASH,-1,0x1)
Character.edit_action_parameters(HUMANOID,0x10,File.HUMANOID_ANIM_RUN,-1,0x1)
Character.edit_action_parameters(HUMANOID,0x11,File.HUMANOID_ANIM_RUN_BRAKE,-1,0x1)
Character.edit_action_parameters(HUMANOID,0x12,File.HUMANOID_ANIM_TURN,-1,0x1)
