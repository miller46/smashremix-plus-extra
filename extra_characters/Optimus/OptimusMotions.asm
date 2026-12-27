// Original in-place Optimus acting on the unchanged native movement clocks.
// command=-1 retains inherited slope/footstep/Turn events; no callback or physics edit.
Character.edit_action_parameters(OPTIMUS,0xA,File.OPTIMUS_ANIM_IDLE,-1,0x1)
Character.edit_action_parameters(OPTIMUS,0xB,File.OPTIMUS_ANIM_WALK_SLOW,-1,0x1)
Character.edit_action_parameters(OPTIMUS,0xC,File.OPTIMUS_ANIM_WALK_MEDIUM,-1,0x1)
Character.edit_action_parameters(OPTIMUS,0xD,File.OPTIMUS_ANIM_WALK_FAST,-1,0x1)
Character.edit_action_parameters(OPTIMUS,0xF,File.OPTIMUS_ANIM_DASH,-1,0x1)
Character.edit_action_parameters(OPTIMUS,0x10,File.OPTIMUS_ANIM_RUN,-1,0x1)
Character.edit_action_parameters(OPTIMUS,0x11,File.OPTIMUS_ANIM_RUN_BRAKE,-1,0x1)
Character.edit_action_parameters(OPTIMUS,0x12,File.OPTIMUS_ANIM_TURN,-1,0x1)
