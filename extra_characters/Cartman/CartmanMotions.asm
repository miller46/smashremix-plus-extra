// Original in-place Cartman acting on the unchanged native movement clocks.
// command=-1 retains inherited slope/footstep/Turn events; no callback or physics edit.
Character.edit_action_parameters(CARTMAN,0xA,File.CARTMAN_ANIM_IDLE,-1,0x1)
Character.edit_action_parameters(CARTMAN,0xB,File.CARTMAN_ANIM_WALK_SLOW,-1,0x1)
Character.edit_action_parameters(CARTMAN,0xC,File.CARTMAN_ANIM_WALK_MEDIUM,-1,0x1)
Character.edit_action_parameters(CARTMAN,0xD,File.CARTMAN_ANIM_WALK_FAST,-1,0x1)
Character.edit_action_parameters(CARTMAN,0xF,File.CARTMAN_ANIM_DASH,-1,0x1)
Character.edit_action_parameters(CARTMAN,0x10,File.CARTMAN_ANIM_RUN,-1,0x1)
Character.edit_action_parameters(CARTMAN,0x11,File.CARTMAN_ANIM_RUN_BRAKE,-1,0x1)
Character.edit_action_parameters(CARTMAN,0x12,File.CARTMAN_ANIM_TURN,-1,0x1)
