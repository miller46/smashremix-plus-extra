"""Stage and compile only Zangief under the shared lease. Versioned, never overwrites a delivered ROM."""
import json,os,sys,shutil,subprocess,time,hashlib,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human'),str(Path(__file__).parent)]
from build import prepare,sha,write
from seed import BASE
import yaml
D=ROOT/'artifacts/zangief/cyclone'
OLD=D/'old'
def put(p,s):p.write_text(s,encoding='utf8',newline='\n')
def rules(pkg,step):
    def expand(s):return s.replace('HUMANOID','ZANGIEF').replace('Humanoid','Zangief')
    def include(name):
        target=expand(name)
        put(pkg/target,expand((BASE/'rules'/name).read_text(encoding='utf8')))
        return 'include "./'+target+'"\n'
    s=(OLD/'main.asm').read_text().split('// Owned original crouch')[0]
    s='\n'.join(l for l in s.splitlines() if 'Action.Idle,' not in l)+'\n'
    s+='scope Zangief {\n'+include('HumanoidMotions.asm')
    air=include('HumanoidAirMotions.asm')
    if step<4:
        p=pkg/'ZangiefAirMotions.asm';put(p,p.read_text().split('Character.edit_action_parameters(ZANGIEF,0x14')[0])
    s+=air
    for act,k in [('Crouch','CROUCH'),('CrouchIdle','CROUCH_IDLE'),('CrouchEnd','CROUCH_END')]:
        s+=f'Character.edit_action_parameters(ZANGIEF,Action.{act},File.ZANGIEF_ANIM_{k},-1,0x1)\n'
    if step<5:
        s+='include "./tilt_data.asm"\n'+'\n'.join(l for l in (OLD/'main.asm').read_text().splitlines() if 'ZANGIEF_ANIM_TILT_' in l)+'\n'
    if step>=2:
        s+=include('HumanoidGrabs.asm')
        grab=expand((BASE/'rules/grabs_data.asm').read_text())
        grab=grab.replace('18,-4,4,34','15,0,0,119').replace('8,45,85,0,45','10,68,83,0,67').replace('9,45,90,0,45','13,40,92,0,72')
        put(pkg/'grabs_data.asm',grab)
    if step>=5:
        from strikes import combat
        s+=include('HumanoidAttacks.asm')+include('HumanoidDash.asm')+include('HumanoidCombat.asm')
        combat(pkg,step)
    if step>=7:
        s+=include('HumanoidTaunt.asm')+include('menus_data.asm')+include('HumanoidEntrance.asm')
    s+='}\n'
    if step>=3:
        from specials import install
        s=install(s,pkg)
    put(pkg/'main.asm',s)
    cfg=yaml.safe_load((OLD/'config.yaml').read_text())
    cfg['attributes']['size_multi']=1.08
    if step>=3:
        from build import fit_hurtboxes
        cfg['attributes'].update(weight=.82,walk_speed_multi=.264,dash_speed=49.,run_speed=44.,aerial_speed_max_x=26.,
                                 hurtboxes=fit_hurtboxes(dict(build=1.16,waist=1.24,head=1.07)))
    if step>=7:
        keys=['effort','heave','roar','hurt','laugh','dare']
        cfg.update(sounds={f'7FA{i}':k for i,k in enumerate(keys)},announcer_fgm='7FA4')
        cfg['attributes'].update(attack_sfx_1='7FA0',attack_sfx_2='7FA1',attack_sfx_3='7FA2',heavy_lift_fgm='7FA1',
                                damaged_fgm='7FA3',death_fgm='7FA3',death_fgm_2='7FA2',star_ko_fgm='7FA2')
        for file,before,after in [
            ('ZangiefTaunt.asm','Moveset.AFTER(12)','Moveset.AFTER(12)\\n    Moveset.SFX(0x002B)\\n    Moveset.AFTER(24)\\n    Moveset.VOICE(Zangief.FGM.DARE)'),
            ('moves_data.asm','Moveset.THROW_DATA(throw_data)','Moveset.THROW_DATA(throw_data)\\n    Moveset.VOICE(Zangief.FGM.HEAVE)'),
            ('moves_data.asm','    spin_moveset:','    spin_moveset:\\n    Moveset.VOICE(Zangief.FGM.ROAR)'),
            ('combat_data.asm','    fsmash:','    fsmash:\\n    Moveset.VOICE(Zangief.FGM.EFFORT)')]:
            p=pkg/file
            assert before in p.read_text()
            put(p,p.read_text().replace(before,after.replace('\\n','\n')))
    if step>=7:
        put(pkg/'README.md',"""# Zangief · Red Cyclone

Source mesh and eight BMP maps supplied in the local CadNav 22670 archive.
Credit CadNav.com. Original game and ripper remain unverified.
See scripts/zangief/source-lock.json for pinned members and docs/zangief-cyclone.md for the current pass.
This folder is the matched package. Keep the scene, rig profile, model,
sounds, moves, animation bindings, clips and both resource lists together.
The selection sound is a laugh. All six dry takes are original Sound renders.
This package replaces the previous fighter only in the scoped build.
""")
        p=pkg/'ZangiefTaunt.asm'
        put(p,'// Chest beat and beckon. Keep the native 60-tick flag.\n'+'scope ZangiefTaunt'+p.read_text().split('scope ZangiefTaunt')[1])
    put(pkg/'config.yaml',yaml.safe_dump(cfg,sort_keys=False))
def build(version,*,frozen=False):
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    assert re.fullmatch('Z[0-9][0-9][a-z0-9]*',version)
    out=D/version;pkg=out/'Zangief';step=int(version[1:3])
    rom=out/f'ZANGIEF-{version}-SRAM32.z64'
    if rom.exists():raise FileExistsError(rom)
    info=json.loads((pkg/'animation_sources.json').read_bytes())
    assert sha(pkg/'zangief.blend')==json.loads((pkg/'export-manifest.json').read_bytes())['source_blend_sha256']
    for k,v in info.items():assert sha(pkg/'animations'/(k+'.bin'))==v['sha256']
    if not frozen:rules(pkg,step)
    write(out/'sources.json',{p.relative_to(pkg).as_posix():sha(p) for p in pkg.rglob('*') if p.is_file()})
    work=D/'workspace'
    if not work.exists():prepare(work)
    if not (work/'smashremix/build').exists():shutil.copytree(ROOT/'smashremix/build',work/'smashremix/build')
    for f in ('smashremix/main.asm','smashremix/roms/filename_overrides.txt'):shutil.copyfile(ROOT/f,work/f)
    assert sha(ROOT/'src/InputDelay.asm')==sha(ROOT/'smashremix/src/InputDelay.asm')==sha(work/'smashremix/src/InputDelay.asm')
    target=work/'extra_characters/Zangief'
    if target.exists():
        # Archive the former generated inputs in this private workspace only.
        previous=out/'preceding-inputs'
        while previous.exists():previous=previous.with_name(previous.name+'-retry')
        target.rename(previous)
    shutil.copytree(pkg,target)
    start=time.time()
    for label,cmd in [('append',[sys.executable,'-u','character_appender.py','--single_character','Zangief']),
                      ('assemble',['cmd.exe','/d','/c','patch_extra.bat'])]:
        print(label,flush=True)
        log=out/(label+'.log')
        with log.open('wb') as stream:
            run=subprocess.run(cmd,cwd=work,env=dict(os.environ,PYTHONUTF8='1'),stdout=stream,stderr=subprocess.STDOUT,timeout=420)
        if run.returncode:print(log.read_text(errors='replace')[-1400:]);raise RuntimeError(label)
    text=(work/'output.log').read_text(errors='replace')
    assert 'Not enough SRAM!' not in text and re.search('Added Character: Zangief',text,re.I)
    ident=re.search(r'\bZangief ID: (0x[0-9a-f]+)',text,re.I)[1]
    assert sha(work/'src/InputDelay.asm')==sha(ROOT/'src/InputDelay.asm')
    for f in ('ssb64asm_extra.z64','logfile.log','output.log','src/File.asm','build/sram-layout.json'):
        src=work/f
        assert src.stat().st_mtime>=start-1
        shutil.copyfile(src,rom if f.endswith('.z64') else out/src.name)
    write(out/'build.json',dict(rom=rom.name,sha256=sha(rom),rom_sha256=sha(rom),symbols_sha256=sha(out/'logfile.log'),id=ident,clips=len(info),input_delay=sha(work/'src/InputDelay.asm')))
    print('Built',rom.name,ident,sha(rom),flush=True)
if __name__=='__main__':build(sys.argv[1])
