scope GyaradosTaunt {
    taunt:
    Moveset.AFTER(25)
    Moveset.CREATE_GFX(12,0x7B,0,0,0,4,4,4)
    Moveset.SFX(GyaradosSounds.FGM.ROAR)
    Moveset.AFTER(60)
    Moveset.SET_FLAG(1)
    Moveset.END()
}
Character.edit_action_parameters(GYARADOS,0xBD,File.GYARADOS_ANIM_TAUNT,GyaradosTaunt.taunt,0x00000001)
