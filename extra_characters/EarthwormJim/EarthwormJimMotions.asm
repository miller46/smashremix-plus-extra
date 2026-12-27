// Original in-place EarthwormJim acting on the unchanged native movement clocks.
// command=-1 retains inherited slope/footstep/Turn events; no callback or physics edit.
Character.edit_action_parameters(EARTHWORMJIM,0xA,File.EARTHWORMJIM_ANIM_IDLE,-1,0x1)
Character.edit_action_parameters(EARTHWORMJIM,0xB,File.EARTHWORMJIM_ANIM_WALK_SLOW,-1,0x1)
Character.edit_action_parameters(EARTHWORMJIM,0xC,File.EARTHWORMJIM_ANIM_WALK_MEDIUM,-1,0x1)
Character.edit_action_parameters(EARTHWORMJIM,0xD,File.EARTHWORMJIM_ANIM_WALK_FAST,-1,0x1)
Character.edit_action_parameters(EARTHWORMJIM,0xF,File.EARTHWORMJIM_ANIM_DASH,-1,0x1)
Character.edit_action_parameters(EARTHWORMJIM,0x10,File.EARTHWORMJIM_ANIM_RUN,-1,0x1)
Character.edit_action_parameters(EARTHWORMJIM,0x11,File.EARTHWORMJIM_ANIM_RUN_BRAKE,-1,0x1)
Character.edit_action_parameters(EARTHWORMJIM,0x12,File.EARTHWORMJIM_ANIM_TURN,-1,0x1)
