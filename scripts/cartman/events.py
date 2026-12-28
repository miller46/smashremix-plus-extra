"""Bake event clocks from the markers on the reopened scene."""
import json
from pathlib import Path
import shutil
import yaml
from source import PKG, BASE, write

HERE=Path(__file__).parent
LEFT=(10,0,0,0,108)
RIGHT=(16,0,0,0,108)
HEAD=(12,0,110,0,181)
BELLY=(6,0,-22,91,159)
BOOT=(23,0,0,0,130)
POWER={
    'JAB_1':(4,48,26,40,[LEFT,(0,0,154,213,109)]),
    'JAB_2':(6,41,40,80,[RIGHT,(0,0,169,224,108)]),
    'FTILT_HIGH':(10,62,38,82,[LEFT,(0,0,294,217,110)]),
    'FTILT':(10,38,35,83,[LEFT,(0,0,184,219,113)]),
    'FTILT_LOW':(10,26,31,81,[LEFT,(0,0,119,219,110)]),
    'UTILT':(10,86,40,80,[HEAD,LEFT,(0,0,244,201,127)]),
    'DTILT':(8,66,32,74,[BOOT,(0,0,96,273,123)]),
    'DASH_ATTACK':(13,53,44,87,[BELLY,HEAD,(0,0,148,246,145)]),
    'FSMASH':(18,38,43,93,[(6,0,-48,174,221),(0,0,205,391,179)]),
    'USMASH':(16,86,40,91,[(12,0,88,75,222),(12,0,155,-58,181),(0,0,342,202,160)]),
    'DSMASH':(16,53,45,90,[(23,0,0,0,191),(28,0,0,0,191),(0,0,105,0,186)]),
    'NAIR':(9,51,28,77,[LEFT,RIGHT,BELLY,(0,0,153,-216,122)]),
    'FAIR':(13,42,40,88,[HEAD,BELLY,(0,0,198,255,135)]),
    'BAIR':(14,39,42,88,[(0,0,175,-292,162),(0,0,182,-116,130)]),
    'UAIR':(12,84,37,86,[HEAD,LEFT,RIGHT]),
    'DAIR':(15,270,28,79,[BOOT,(28,0,0,0,132),(0,0,29,0,166)]),
    'NSP_GROUND':(14,42,44,91,[(8,0,256,0,101),(8,0,100,0,109),RIGHT,(0,0,185,216,114)]),
    'NSP_AIR':(12,41,41,87,[(8,0,256,0,101),(8,0,100,0,109),RIGHT,(0,0,184,220,111)]),
    'USP_GROUND':(11,82,51,78,[(12,0,110,0,215),(0,0,191,108,193),(0,0,12,-75,184)]),
    'USP_AIR':(11,82,51,78,[(12,0,110,0,215),(0,0,191,108,193),(0,0,12,-75,184)])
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
    if k.startswith('DSP'):
        at(m['LIFT'])
        cmds.append('Moveset.SFX(0x002B)')
        at(m['GULP'])
        cmds.extend(['Moveset.VOICE_2(Cartman.FGM.BEEFCAKE)','Moveset.SCREEN_SHAKE(0)',
                     'Moveset.CREATE_GFX(0,18,0,24,0,18,0,18)','Moveset.END()'])
        return cmds
    if 'AUTO_CANCEL_OFF' in m or k.startswith('JAB'):
        cmds.append('dw 0x58000000')
    if 'AUTO_CANCEL_OFF' in m:
        at(m['AUTO_CANCEL_OFF'])
        cmds.append('dw 0x58000064')
    def punch(key,start,end):
        damage,angle,base,scaling,boxes=POWER[key]
        at(start)
        if damage>=13:
            cmds.append('Moveset.VOICE(Cartman.FGM.EFFORT)')
        cmds.append('Moveset.SFX(0x002B)')
        if k=='DSMASH':
            cmds.extend(['Moveset.SCREEN_SHAKE(1)','Moveset.CREATE_GFX(0,18,0,14,250,18,0,23)',
                         'Moveset.CREATE_GFX(0,18,0,14,-250,18,0,23)'])
        if k in ('FSMASH','USMASH','USP_GROUND'):
            cmds.append('Moveset.CREATE_GFX(0,18,0,15,-80,20,0,23)')
        for i,(bone,x,y,z,r) in enumerate(boxes):
            # The smashes and Up B have dedicated radii above. Add 12% to
            # the other damaging moves without altering grabs or hurtboxes.
            if not key.endswith('SMASH') and not key.startswith('USP'):
                r=round(1.12*r)
            air=1
            shield=3 if damage>=16 else 0
            level=2 if damage>=12 else 1
            cmds.append(f'Moveset.HITBOX({bone},{i},0,{x},{y},{z},{r},1,{air},{damage},{shield},0,1,{base},0,{scaling},{angle},0,{level})')
        at(end)
        cmds.append('Moveset.END_HITBOXES()')
    punch(k,m['HIT_ON'],m['HIT_OFF'])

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
    lines=['// Generated from the saved Cartman markers.',f'scope Cartman{name}Data {{',*prefix]
    for k in slots:
        lines.extend(['    '+k.lower()+':',*('    '+s for s in events(k,clips))])
    for k in extra:
        lines.extend(['    '+k+':','    Moveset.END_HITBOXES()','    Moveset.END()'])
    emit(file,[*lines,'}'])


def install():
    clips=json.loads((PKG/'animation_sources.json').read_bytes())
    for f in ('CartmanSky.asm','CartmanSpecial.asm'):
        shutil.copyfile(HERE/f,PKG/f)
    group('moves_data.asm','Moves',[s for s in POWER if 'SP_' in s]+['DSP_GROUND','DSP_AIR'],clips,prefix=[
        '    constant LEAP_LAUNCH(%d)' % clips['USP_AIR']['markers']['LAUNCH'],
        '    constant LEAP_DURATION(%d)' % clips['USP_AIR']['duration_ticks'],
        '    constant BATON_DURATION(%d)' % clips['NSP_AIR']['duration_ticks'],
        '    constant BULK_DURATION(%d)' % clips['DSP_AIR']['duration_ticks'],
        '    constant GULP(%d)' % clips['DSP_AIR']['markers']['GULP'],'    leap_lift:','    float32 44.0,126.0',
        '    fall_drift:','    float32 1.0','    landing_speed:','    float32 1.0'])
    cfg=yaml.safe_load((PKG/'config.yaml').read_text())
    cfg.update(sounds={'7FA0':'effort','7FA1':'hurt','7FA2':'beefcake','7FA3':'authority'})
    cfg['attributes'].update(death_fgm='7FA1',death_fgm_2='7FA1',star_ko_fgm='7FA1',damaged_fgm='7FA1',
                   attack_sfx_1='7FA0',attack_sfx_2='7FA0',attack_sfx_3='7FA0',heavy_lift_fgm='7FA0')
    (PKG/'config.yaml').write_text(yaml.safe_dump(cfg,sort_keys=False),newline='\n')
    main=(BASE/'rules/main.asm').read_text().splitlines()[1:]
    lines=['// Cartman uses the native 26 joint skeleton and his own special dispatch.']+[
           l.replace('HUMANOID','CARTMAN').replace('Humanoid','Cartman') for l in main]
    lines+=['include "./moves_data.asm"','include "./CartmanSpecial.asm"','include "./CartmanSky.asm"']
    for sp,ground,air,number,prefix in [('NSP','E4','E5','12','baton_'),('USP','EB','EE','13',''),('DSP','E6','E7','14','bulk_')]:
        for state,id in [('ground',ground),('air',air)]:
            scope='CartmanSky' if sp=='USP' else 'CartmanSpecial'
            key=sp+'_'+state.upper()
            lines+=[f'Character.edit_action_parameters(CARTMAN,0x{id},File.CARTMAN_ANIM_{key},CartmanMovesData.{key.lower()},0x1)',
                    f'Character.edit_action(CARTMAN,0x{id},0x{number},{scope}.main_,0,CartmanSpecial.physics_,{scope}.collision_)',
                    f'Character.table_patch_start({state}_{sp.lower()},Character.id.CARTMAN,4)',
                    f'dw {scope}.{prefix}{state}_','OS.patch_end()']
    lines+=['Character.edit_action_parameters(CARTMAN,0x3A,File.CARTMAN_ANIM_FALL_SPECIAL,-1,0x1)',
            'Character.edit_action_parameters(CARTMAN,0x3B,File.CARTMAN_ANIM_LANDING_SPECIAL,-1,0x1)']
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
        grab=grab.replace(old,'16,0,0,0,0,0,145')
    assert '16,0,0,0,0,0,145' in grab
    emit('grabs_data.asm',grab.splitlines())
    replace('CartmanTaunt.asm','Moveset.AFTER(12)','Moveset.AFTER(2)\n    Moveset.VOICE_2(Cartman.FGM.AUTHORITY)')
    replace('CartmanTaunt.asm','Quiet gesture','Orders P2 around')
    replace('menus_data.asm','CARTMAN,4,File.CARTMAN_ANIM_MENU_WAIT','CARTMAN,4,File.CARTMAN_ANIM_MENU_SELECTED')
    emit('main.asm',lines)
