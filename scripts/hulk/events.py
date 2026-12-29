"""Bake event clocks from the markers on the reopened scene."""
import json
from pathlib import Path
import shutil
import yaml
from source import PKG, BASE, write

HERE=Path(__file__).parent
FORWARD=[(10,48,0,0,95),(9,58,0,0,89)]
CROSS=[(16,48,0,0,97),(15,60,0,0,87)]
BOTH=[FORWARD[0],CROSS[0],FORWARD[1],CROSS[1]]
POWER={
    'JAB_1': (4,45,25,42,FORWARD),
    'JAB_2': (7,42,38,85,CROSS),
    'FTILT_HIGH':(11,59,39,86,FORWARD),
    'FTILT':(11,38,39,86,FORWARD),
    'FTILT_LOW':(11,25,39,86,FORWARD),
    'UTILT': (10,89,41,79,CROSS+[(6,0,107,36,110)]),
    'DTILT': (9,72,35,79,FORWARD+[(0,0,95,147,105)]),
    'DASH_ATTACK': (15,47,42,86,CROSS+[(14,33,0,0,121),(6,0,40,52,133)]),
    'FSMASH': (20,39,38,96,CROSS+[(14,87,0,0,100)]),
    'USMASH': (17,87,44,91,BOTH),
    'DSMASH': (14,42,33,88,FORWARD),
    'DSMASH_BACK': (16,138,39,90,CROSS),
    'NAIR': (9,48,30,74,BOTH),
    'FAIR': (14,41,34,92,BOTH),
    'BAIR': (13,37,44,92,CROSS+[(14,88,0,0,89)]),
    'UAIR': (11,86,38,86,BOTH),
    'DAIR': (15,270,26,79,BOTH),
    'NSP_GROUND':(16,37,50,88,[(10,45,0,0,128),(16,45,0,0,128),(0,0,333,191,137),(0,0,334,488,151)]),
    'NSP_AIR':(14,39,44,84,[(10,45,0,0,128),(16,45,0,0,128),(0,0,333,191,137),(0,0,334,488,151)]),
    'USP_GROUND':(13,78,57,78,CROSS+[(12,0,12,4,116),(0,0,249,123,142)]),
    'USP_AIR':(13,78,57,78,CROSS+[(12,0,12,4,116),(6,0,57,14,138)]),
    'DSP_GROUND':(18,76,46,85,[(0,0,83,273,169),(0,0,80,-273,169),(0,0,98,0,161),(10,55,0,0,99)]),
    'DSP_AIR':(16,270,28,83,BOTH)
}


def events(k,clips):
    m=clips[k]['markers']
    cmds=['Moveset.END_HITBOXES()']
    t=0
    def at(f):
        nonlocal t
        assert f>=t and f<=clips[k]['duration_ticks']
        if f>t:cmds.append(f'Moveset.WAIT({f-t})')
        t=f
    if 'AUTO_CANCEL_OFF' in m or k.startswith('JAB'):
        cmds.append('dw 0x58000000')
    if 'AUTO_CANCEL_OFF' in m:
        at(m['AUTO_CANCEL_OFF'])
        cmds.append('dw 0x58000064')
    if k.startswith('NSP'):
        assert m['CONTACT']==m['HIT_ON']
        at(m['CALL'])
        cmds.extend(['Moveset.SET_FLAG(1)','Moveset.VOICE_2(Hulk.FGM.EFFORT)'])
    def punch(key,start,end):
        damage,angle,base,scaling,boxes=POWER[key]
        at(start)
        if k.startswith('NSP'):
            cmds.extend(['Moveset.SFX(Hulk.FGM.CLAP)','Moveset.CREATE_GFX(0,31,0,335,475,12,16,20)',
                         'Moveset.SCREEN_SHAKE(0)'])
        else:
            if damage>=13:
                cmds.append('Moveset.VOICE(Hulk.FGM.EFFORT)')
            cmds.append('Moveset.SFX(0x002B)')
        if k=='DSP_GROUND':
            cmds.extend(['Moveset.CREATE_GFX(0,18,0,14,279,18,0,23)',
                         'Moveset.CREATE_GFX(0,18,0,14,-279,18,0,23)','Moveset.SCREEN_SHAKE(1)'])
        if k in ('FSMASH','USMASH','USP_GROUND'):
            cmds.append('Moveset.CREATE_GFX(0,18,0,15,-80,20,0,23)')
        for i,(bone,x,y,z,r) in enumerate(boxes):
            air=int(k!='DSP_GROUND' or bone!=0)
            shield=3 if damage>=16 else 0
            level=2 if damage>=12 else 1
            cmds.append(f'Moveset.HITBOX({bone},{i},0,{x},{y},{z},{r},1,{air},{damage},{shield},0,1,{base},0,{scaling},{angle},0,{level})')
        at(end)
        cmds.append('Moveset.END_HITBOXES()')
    punch(k,m['HIT_ON'],m['HIT_OFF'])
    if k.startswith('NSP'):
        at(m['CLOSE'])
        cmds.append('dw 0x58000000')
    if k=='DSMASH':
        punch('DSMASH_BACK',m['HIT_2_ON'],m['HIT_2_OFF'])
    if 'COMBO_ON' in m:
        at(m['COMBO_ON'])
        cmds.append('dw 0x58000001')
    if 'AUTO_CANCEL_ON' in m:
        at(m['AUTO_CANCEL_ON'])
        cmds.append('dw 0x58000000')
    return cmds+['Moveset.END()']


def emit(file,lines):
    (PKG/file).write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')


def group(file,name,slots,clips,extra=(),prefix=()):
    lines=['// Generated from the saved Hulk markers.',f'scope Hulk{name}Data {{',*prefix]
    for k in slots:
        lines.extend(['    '+k.lower()+':',*('    '+s for s in events(k,clips))])
    for k in extra:
        lines.extend(['    '+k+':','    Moveset.END_HITBOXES()','    Moveset.END()'])
    emit(file,[*lines,'}'])


def install(full):
    clips=json.loads((PKG/'animation_sources.json').read_bytes())
    for f in ('HulkSky.asm','HulkSpecial.asm'):
        shutil.copyfile(HERE/f,PKG/f)
    group('moves_data.asm','Moves',[s for s in POWER if 'SP_' in s],clips,prefix=[
        '    constant LEAP_LAUNCH(%d)' % clips['USP_AIR']['markers']['LAUNCH'],
        '    constant LEAP_DURATION(%d)' % clips['USP_AIR']['duration_ticks'],
        '    constant CLAP_DURATION(%d)' % clips['NSP_AIR']['duration_ticks'],
        '    constant SMASH_DURATION(%d)' % clips['DSP_AIR']['duration_ticks'],
        '    constant DIVE(11)','    leap_lift:','    float32 33.0,105.0',
        '    fall_drift:','    float32 0.86','    landing_speed:','    float32 1.0'])
    cfg=yaml.safe_load((PKG/'config.yaml').read_text())
    cfg.update(sounds={'7FA0':'effort','7FA1':'hurt','7FA2':'roar','7FA3':'announcer','7FA4':'clap'},announcer_fgm='7FA3')
    cfg['attributes'].update(death_fgm='7FA1',death_fgm_2='7FA2',star_ko_fgm='7FA2',damaged_fgm='7FA1',
                   attack_sfx_1='7FA0',attack_sfx_2='7FA0',attack_sfx_3='7FA0',heavy_lift_fgm='7FA0')
    (PKG/'config.yaml').write_text(yaml.safe_dump(cfg,sort_keys=False),newline='\n')
    main=(BASE/'rules/main.asm').read_text().splitlines()[1:]
    lines=['// Hulk uses the native 26 joint skeleton and his own special dispatch.']+[
           l.replace('HUMANOID','HULK').replace('Humanoid','Hulk') for l in main]
    lines+=['include "./moves_data.asm"','include "./HulkSpecial.asm"','include "./HulkSky.asm"']
    for sp,ground,air,number,prefix in [('NSP','E4','E5','12','clap_'),('USP','EB','EE','13',''),('DSP','E6','E7','14','smash_')]:
        for state,id in [('ground',ground),('air',air)]:
            scope='HulkSky' if sp=='USP' else 'HulkSpecial'
            key=sp+'_'+state.upper()
            lines+=[f'Character.edit_action_parameters(HULK,0x{id},File.HULK_ANIM_{key},HulkMovesData.{key.lower()},0x1)',
                    f'Character.edit_action(HULK,0x{id},0x{number},{scope}.main_,0,HulkSpecial.physics_,{scope}.collision_)',
                    f'Character.table_patch_start({state}_{sp.lower()},Character.id.HULK,4)',
                    f'dw {scope}.{prefix}{state}_','OS.patch_end()']
    lines+=['Character.edit_action_parameters(HULK,0x3A,File.HULK_ANIM_FALL_SPECIAL,-1,0x1)',
            'Character.edit_action_parameters(HULK,0x3B,File.HULK_ANIM_LANDING_SPECIAL,-1,0x1)']
    if full:
        group('attacks_data.asm','Attacks',list(POWER)[:7],clips,['inactive'])
        group('dash_data.asm','Dash',['DASH_ATTACK'],clips)
        group('combat_data.asm','Combat',['FSMASH','USMASH','DSMASH','NAIR','FAIR','BAIR','UAIR','DAIR'],clips,
              ['landing_'+s for s in ('nair','fair','bair','uair','dair')])
        def replace(name,old,new):
            path=PKG/name
            src=path.read_text()
            if new not in src:
                assert old in src
                path.write_text(src.replace(old,new),newline='\n')
        grab=(PKG/'grabs_data.asm').read_text()
        for old in ('16,0,0,18,-4,4,34','16,0,0,44,0,0,112'):
            grab=grab.replace(old,'16,0,0,20,0,0,123')
        assert '16,0,0,20,0,0,123' in grab
        emit('grabs_data.asm',grab.splitlines())
        replace('HulkTaunt.asm','Moveset.AFTER(12)','Moveset.AFTER(23)\n    Moveset.VOICE_2(Hulk.FGM.ROAR)')
        replace('HulkTaunt.asm','// Quiet gesture;','// Chest beat and bellow;')
        replace('HulkAttacks.asm','punch/kick','punch')
        replace('menus_data.asm','HULK,4,File.HULK_ANIM_MENU_WAIT',
                'HULK,4,File.HULK_ANIM_MENU_SELECTED')
        replace('HulkEntrance.asm','Original quiet90+30 arrival','Heavy landing, 90+30 ticks')
        replace('HulkEntrance.asm','No donor car, new teleport effect, sound, persistent cache or callback.',
                'The bellow follows the landing. No car or persistent effect.')
        replace('HulkEntrance.asm','Moveset.SET_FLAG(2)','Moveset.SET_FLAG(2)\n    Moveset.AFTER(18)\n    Moveset.VOICE_2(Hulk.FGM.ROAR)')
    emit('main.asm',lines)
