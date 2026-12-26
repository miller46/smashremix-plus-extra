"""Route the new clips in the isolated Mises package."""
from stage import *
from review import read
import yaml
from build import fit_hurtboxes
RULES=ROOT/'extra_characters/_BaseHuman/rules'

def emit(p,text):p.write_text(text.rstrip()+'\n',encoding='utf8',newline='\n')
def native(name):return (RULES/name).read_text().replace('HUMANOID','MISES').replace('Humanoid','Mises')
def bind(pkg):
    slots=read(pkg/'animation_sources.json')
    orig=HOME/'prior'
    lines=[(orig/'main.asm').read_text().split('// Down B')[0].rstrip()]
    for i,k in [(0,'MENU_WAIT'),(4,'MENU_SELECTED')]:
        lines.append(f'Character.edit_menu_action_parameters(MISES,{i},File.MISES_ANIM_{k},MisesMovesData.empty_moveset,0x1)')
    for i,k in enumerate(('CROUCH','CROUCH_IDLE','CROUCH_END'),28):
        lines.append(f'Character.edit_action_parameters(MISES,0x{i:X},File.MISES_ANIM_{k},-1,0x1)')
    if 'DSP_AIR' in slots:
        import special
        lines.insert(0,'scope MisesSounds {\n}')
        lines.append(special.BIND)
        lines.extend(native('HumanoidMotions.asm').splitlines()[3:])
        lines.append(native('HumanoidAirMotions.asm'))
        emit(pkg/'MisesSpecial.asm',special.specials((orig/'MisesSpecial.asm').read_text()))
        emit(pkg/'moves_data.asm',special.data())
        special.sound(pkg)
    if 'GRAB' in slots:
        import bookfight
        bookfight.install(pkg,lines)
    cfg=yaml.safe_load((orig/'config.yaml').read_text())
    info=read(pkg/'export-manifest.json')['model']
    if 'suits' in info:
        import suits
        suits.install(pkg,BASE,info,lines,emit)
        cfg['num_costumes']=4
    emit(pkg/'main.asm','\n'.join(lines))
    cfg['attributes']['hurtboxes']=fit_hurtboxes(dict(build=1.,waist=1.,head=1.04))
    if 'DSP_AIR' in slots:
        cfg['sounds']={'7EF1':'slam'}
        cfg['sounds_special']={'7EF1':dict(sample_rate=16000,fgm_type='VOICE',reverb=0,length=-1,loop=False)}
    if 'GRAB' in slots:
        cfg['sounds']['7EF2']='announcer'
        cfg['sounds_special']['7EF2']=cfg['sounds_special']['7EF1'].copy()
        cfg['announcer_fgm']='7EF2'
    emit(pkg/'config.yaml',yaml.safe_dump(cfg,sort_keys=False))
if __name__=='__main__':bind(HOME/sys.argv[1]/'Mises')
