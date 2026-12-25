// Original in-place Zangief acting on the unchanged native movement clocks.
// command=-1 retains inherited slope/footstep/Turn events; no callback or physics edit.
Character.edit_action_parameters(ZANGIEF,0xA,File.ZANGIEF_ANIM_IDLE,-1,0x1)
Character.edit_action_parameters(ZANGIEF,0xB,File.ZANGIEF_ANIM_WALK_SLOW,-1,0x1)
Character.edit_action_parameters(ZANGIEF,0xC,File.ZANGIEF_ANIM_WALK_MEDIUM,-1,0x1)
Character.edit_action_parameters(ZANGIEF,0xD,File.ZANGIEF_ANIM_WALK_FAST,-1,0x1)
Character.edit_action_parameters(ZANGIEF,0xF,File.ZANGIEF_ANIM_DASH,-1,0x1)
Character.edit_action_parameters(ZANGIEF,0x10,File.ZANGIEF_ANIM_RUN,-1,0x1)
Character.edit_action_parameters(ZANGIEF,0x11,File.ZANGIEF_ANIM_RUN_BRAKE,-1,0x1)
Character.edit_action_parameters(ZANGIEF,0x12,File.ZANGIEF_ANIM_TURN,-1,0x1)
