"""Qualify the combined cartridge. Use the lease, one process at a time."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
from build_roster_r45 import (A, BASE, DEST, OUT, PEOPLE, RELEASE, REVISIONS, ROM, ROOT, W,
                              delay, digest, inventory, lease, read, sources, write)
from build_bomberman_motion29 import REGRESSIONS, BASELINE
import importlib.util
import struct
import runpy

FROZEN = BASE/'workspace'
R = OUT/ROM
S = OUT/'symbols.log'
sys.path.insert(0,str(ROOT))
from tests.blitz_mips import symbols
from tests.test_css_preview_runtime import CssRom
from tests.css_native_files import compiled_file_table, compiled_fighter_count

def child(label,cmd,cwd=ROOT):
    env=os.environ.copy()
    for prefix in ('CSS','TAGTEAM','SRAM96'):
        env[prefix+'_TEST_ROM']=str(R)
        env[prefix+'_TEST_SYMBOLS']=str(S)
    path=OUT/(label+'.log')
    if path.exists():path.rename(OUT/(label+str(time.time_ns())+'.log'))
    with path.open('xb') as stream:
        result=subprocess.run([sys.executable,'-B','-u',*cmd],cwd=cwd,env=env,
                              stdout=stream,stderr=subprocess.STDOUT,timeout=1700)
    log=path.read_text(errors='replace')
    if result.returncode:print(log[-1050:])
    result.check_returncode()
    return log

def boot():
    spec=importlib.util.spec_from_file_location('full_roster_boot_check',BASELINE/'candidate/full_roster_boot_check.py')
    b=importlib.util.module_from_spec(spec)
    text=Path(spec.origin).read_text()
    assert '0x3C0403C0' in text and 'DMA_SOURCE = 0x03C00000' in text
    # The R45 append puts the boot payload at 68 MiB.
    code=text.replace('0x03C00000','0x04400000').replace('0x3C0403C0','0x3C040440')
    exec(compile(code,spec.origin,'exec'),vars(b))
    b.ROOT=W
    report=b.audit(R,S)
    write(OUT/'boot.json',report)
    assert report['offline_boot_checks_passed'] and report['rom_sha256']==sha
    b.write_profile(report,OUT)

def tests():
    log=child('regressions',['-m','unittest',*REGRESSIONS,'tests.test_ninja_body','-v'],FROZEN)
    assert re.search(r'^Ran 81 tests in .*\n\s*OK$',log,re.M)
    print('81 regressions passed')

def heap():
    runtime=FROZEN/'scripts/bomberman/runtime'
    for label,script in [('motion-heap','verify_playtest_heap_v1.py'),('bomberman-callbacks','check_playtest_feedback_v1.py'),
                         ('translation-guard','check_translation_guard_v1.py')]:
        p=OUT/(label+'.json')
        child(label,[runtime/script,'--rom',R,'--symbols',S,'--output',p],FROZEN)
        info=read(p)
        if label=='motion-heap':
            assert info['native_fighters_scanned']==131 and info['all_motion_and_menu_bindings_accounted']
            assert info['capture_identity_verified'] and info['rom_sha256']==sha
        elif label=='bomberman-callbacks':
            assert info['passed'] and info['tests']==23 and not info['failures'] and not info['errors']
        else:assert info['passed'] and all(row['stack_restored'] for row in info['rows'])
        print('Passed',label,flush=True)

def dispatch():
    from audit_grab_wait import audit
    result=audit(OUT)
    write(OUT/'dispatch.json',result)
    assert not result['affected'] and len(result['slots'])==131
    assert all(len(row['cases'])==4 and all(len(v)==1 for v in row['cases'].values()) for row in result['slots'].values())

def tag():
    sys.path[:0]=[str(FROZEN/'scripts/cu_chulainn/r38'),str(FROZEN/'tests')]
    from heaps import V,case
    image=V.TagTeamRom(R)
    a,b,c,d,e,f,g,h,i,j,k,l,m=[int(ids[n],16) for n in
        'BORIS SUBZERO DRAGONITE DRMUNDO ACHILLES KAMEK SCORPION TALL CORE STOUT BLITZ CUCHULAINN BOMBERMAN'.split()]
    rows=[]
    for teams in ([[0],[2],[4],[k]],[[0],[2],[4],[d]],[[a],[b],[a],[b]],[[a,b],[b,a],[k,l],[d,m]],
                  [[c,e],[d,g],[f,b],[i,h,j]], [[c],[c],[c],[c]], [[c],[128],[129],[130]]):
        row=case(image,L,teams)
        print(teams,row.get('completed'),flush=True)
        rows.append(row)
        write(OUT/'tag.json',dict(rom=sha,rows=rows))
        assert row['completed'] and len(row['replacements'])==sum(len(t)-1 for t in teams),row

def castle():
    source=FROZEN/'scripts/cu_chulainn/r38/check_castle.py'
    # The frozen checker used R37's expansion offset for both cartridges.
    code=source.read_text()
    old="labels['Bomberman.BombermanSprites.display_'] - 0x80400000 + 0x3c00000"
    assert code.count(old)==1
    script=OUT/'castle_check.py'
    script.write_text(code.replace(old,old.split(' + ')[0]+" + ((u32(rom,0x1040)&0xffff)<<16)"))
    child('castle',[script,'--candidate',OUT,'--package',W/'extra_characters/Bomberman','--output',OUT/'castle.json'])
    assert read(OUT/'castle.json')['passed']

def payloads():
    image=CssRom(R)
    table=compiled_file_table(image)
    files={k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',(OUT/'File.asm').read_text())}
    packages=read(OUT/'sources.json')
    counts={}
    for name in packages:
        key=name.upper()
        base=L['Character.'+key+'_character_struct']
        assert image.fighter_id(base)==int(ids[key],16)
        if name not in REVISIONS and name not in PEOPLE:continue
        src=W/'build/extra_characters'/name
        for offset,fn in ((0,'main.bin'),(12,'character.bin')):
            assert bytes(table[image.word(base+offset)].extract('data'))==(src/fn).read_bytes(),(name,fn)
        total=0
        for path in (src/'animations').glob('*.bin'):
            sym=key+'_ANIM_'+path.stem.upper()
            assert bytes(table[files[sym]].extract('data'))==path.read_bytes(),(name,path.name)
            total+=1
        assert total>0,name
        counts[name]=total
    assert all(ids[n]==v for n,v in zip(('NBANJO','NPEACH','NCRASH'),('0x80','0x81','0x82')))
    assert len(read(OUT/'sfx.json'))==26
    assert image.data.count(bytes.fromhex('3c08800a91084ae400084040'))>=1
    for n in ('Dragonite','Kamek'):
        print(n,ids[n.upper()])
    print(counts)
    write(OUT/'payloads.json',dict(rom=sha,animations=counts))

def portraits():
    from smashremix_extra.image_appender import get_image_data,rgba5551,interleave
    from tests.blitz_mips import Mips
    image=CssRom(R)
    p=bytes(compiled_file_table(image)[0xA05].extract('data'))
    assert p==(W/'scripts/0A05.bin').read_bytes()
    assert len(p)<0x3fffc and p[0x3f530:0x3fd30]==b'\xff'*2048
    table=L['CharacterSelect.portrait_offset_by_character_table']
    offsets={}
    for n in read(OUT/'sources.json'):
        ref=image.word(table+4*int(ids[n.upper()],16))
        if n=='Rodman':
            assert ref==0x1078
            continue
        src={'CBKnuckles':'MKnuckles','CBMKnuckles':'MKnuckles','Knuckles':'MKnuckles',
             'MRGAWPLUS':'MRGAW','MRGAWTHREED':'MRGAW'}.get(n,n)
        pix,w,h=get_image_data(W/'extra_characters'/src/'portrait.png')
        data=rgba5551(pix)
        interleave(data,h)
        assert p[ref-0x810:ref-0x10]==data,(n,hex(ref))
        offsets[n]=ref
    assert len(set(offsets.values()))==28
    refs=[0x1078,0x30208,0x3b28,0x53e8,*offsets.values()]
    for ref in refs:
        cpu=Mips(image)
        cpu.r[10]=ref
        cpu.r[5]=0x80400000+ref+(0xc60 if ref in (0x3b28,0x53e8) else 0x860)
        expected=cpu.r[5] if ref<0x312c0 else 0x8043fd40
        cpu.run(L['CharacterSelect.roster_flash_'],stop_at=0x800CCFDC)
        assert cpu.r[5]==expected
    bonus=image.block(L['CharacterSelect.bonus_chars'],39)
    order={n:bonus.index(int(ids[n],16))+1 for n in ids if int(ids[n],16) in bonus}
    assert len(order)==39
    write(OUT/'portraits.json',dict(rom=sha,offsets=offsets,bonus_order=order,flashes=len(refs)))
    print(order)

def fixture_folder(name):
    d=DEST/name
    d.mkdir(exist_ok=True)
    for path,target in [(R,ROM),(S,'logfile.log'),(S,'symbols.log'),(OUT/'File.asm','File.asm')]:
        link=d/target
        if not link.exists():os.link(path,link)
        assert link.samefile(path)
    original=read(A/REVISIONS[name]/'build.json')
    inputs=read(OUT/'sources.json')[name]
    assert {k.replace('\\','/'):v for k,v in original['inputs'].items()}==inputs
    write(d/'build.json',dict(sha256=sha,inputs=original['inputs'],fighter_id=ids[name.upper()],id=ids[name.upper()]))
    return d

def fighter(name):
    # Preserve resident math and fighter code, relocate the expansion segment.
    from tests.blitz_mips import CompiledRom
    image=CssRom(R)
    native=CompiledRom.offset
    CompiledRom.offset=staticmethod(lambda a: image.offset(a) if 0x80400000<=a<0x80800000 else native(a))
    d=fixture_folder(name)
    folder=ROOT/'scripts'/dict(Dragonite='dragonite/stadium',Kamek='kamek',DrMundo='drmundo/specials')[name]
    sys.path[:0]=[str(folder),str(ROOT/'tests'),str(ROOT/'scripts/ssb64_model')]
    sys.argv=['check',str(d),'--cpu','--installed','quick']
    import check
    if name=='DrMundo':
        # The constructor imports the standalone test module as blitz_mips.
        from scripts.drmundo.verify_animation_heap import NativeRom
        original=NativeRom.offset
        NativeRom.offset=staticmethod(lambda a: image.offset(a) if 0x80400000<=a<0x80800000 else original(a))
        # Achilles adds a shared damage hook. Let the real parser look up
        # Mundo in the fighter list and verify his original hitbox damage.
        from tests.test_drmundo_recovery_runtime import MundoRecoveryCompiledTests, O
        standalone=MundoRecoveryCompiledTests.fixture
        def with_actor(self):
            cpu=standalone(self)
            cpu.map(0x800466fc,struct.pack('>I',O))
            return cpu
        MundoRecoveryCompiledTests.fixture=with_actor
        check.WORK=W
        check.OUT=DEST
        check.check()
        from verify_fx import decode
        frames=read(A/REVISIONS[name]/'fire.json')
        assert len(frames)==12
        for i,frame in enumerate(frames):
            pc=image.word(L['MundoFireArt.frames']+i*4)
            assert pc==L['MundoFireArt.frame'+str(i)] and decode(image,pc)==frame
        return
    check.check(d)
    if name=='Dragonite':
        for script in ['size','contact','reach','release']:
            runpy.run_path(str(folder/(script+'.py')),run_name='__main__')
        check.OUT=DEST
        runpy.run_path(str(folder/'flight.py'),run_name='__main__')

def dragon():fighter('Dragonite')
def kamek():fighter('Kamek')
def mundo():fighter('DrMundo')

def humans():
    sys.path[:0]=[str(ROOT/'scripts/base_human'),str(ROOT/'tests'),str(ROOT/'scripts/ssb64_model')]
    from throws import test_release
    source=ROOT/'extra_characters/_BaseHuman'
    people=read(source/'people.json')
    assert set(people)==set(PEOPLE)
    rows=test_release(R,L,compiled_file_table(CssRom(R)),people,read(source/'profile.json'))
    assert len(rows)==12
    write(OUT/'human-throws.json',rows)

def skellington():
    log=child('skellington-tests',['tests/test_skellington_back_throw.py','--rom',R,'--symbols',S])
    assert re.search(r'Ran 6 tests .*\n\s*OK\s*$',log)
    child('skellington',['scripts/check_throw_pair.py',OUT,'Skellington'])
    assert read(OUT/'Skellington-throws.json')['passed']

def publish(version='R45', additional=(), project64=None):
    gates='boot preview payloads portraits castle dispatch dragon kamek mundo humans tests heap tag release unit spear scorpion skellington ring matchup'.split()
    gates.extend(additional)
    assert all((OUT/(test+'.ok')).read_text()==sha for test in gates)
    assert read(OUT/'boot.json')['rom_sha256']==sha
    assert read(OUT/'sram-layout.json')['identity_SHA256']!=read(BASE/'candidate/sram-layout.json')['identity_SHA256']
    dispatch_report=read(OUT/'dispatch.json')
    assert dispatch_report['rom_sha256']==sha and not dispatch_report['affected']
    for name in REVISIONS.keys()|set(PEOPLE):
        row=dispatch_report['slots'][ids[name.upper()]+' '+name.upper()]
        assert row['exit']=='0x0',name
    actor=DEST/'Dragonite'
    reach=read(actor/'reach.json')
    assert reach['sha256']==sha
    assert all(row['fighters']==128 and not row['misses'] for row in reach['tests'].values())
    samples=sum(row['checks'] for row in reach['tests'].values())
    assert samples==1658880
    match=read(OUT/'matchup.json')
    assert match['rom']==sha
    assert [p['kind'] for p in match['before']]==[int(ids['DRAGONITE'],16),int(ids['DRMUNDO'],16),0,8]
    assert [p['percent'] for p in match['frames'][-1]]==[0,18,0,0]
    assert read(OUT/'ring.json')['rom']==read(OUT/'release.json')['rom']==sha
    original=read(OUT/'sources.json')
    pinned=sources()
    assert set(original)==set(pinned)
    assert digest(OUT/'sources.json')==info['inputs_sha256']
    assert digest(OUT/'File.asm')==info['file_definitions_sha256']
    for n,(p,_) in pinned.items():
        assert inventory(p)==original[n],n
    delay()
    result=dict(passed=True,rom=sha,version=version,release=RELEASE,
                fighter_slots=131,extras={n:ids[n.upper()] for n in original},gates=gates,
                save_layout=read(OUT/'sram-layout.json')['identity_SHA256'],
                tag_team=len(read(OUT/'tag.json')['rows']),dispatch_cases=4*len(dispatch_report['slots']),
                dragonite_up_smash_vs_mundo=18,
                animations=read(OUT/'payloads.json')['animations'],
                regressions=81, baseline_ninja_tests=22, skellington_tests=6,
                ninja_throws=len(read(OUT/'ring.json')['rows']),
                throw_to_next_grab=len(read(OUT/'release.json')['rows']),
                dragonite_opponents=128,dragonite_checks=samples,manual_emulator=None,manual_N64=None)
    if project64 is not None:
        assert project64['rom_sha256']==sha
        result['project64']=project64
    write(OUT/'qualification.json',result)
    dest=ROOT/'Playtest'/RELEASE
    temp=dest.with_suffix('.partial')
    assert not dest.exists() and not temp.exists()
    shutil.copyfile(R,temp)
    assert digest(temp)==read(OUT/'qualification.json')['rom']==sha
    temp.rename(dest)
    print(dest,digest(dest))

def preview():
    from tests.css_native_files import NativePreviewFiles
    # Compare to the prior full roster, including both original match graphs.
    image=CssRom(R)
    table=compiled_file_table(image)
    old=compiled_file_table(CssRom(BASE/'candidate'/ROM))
    for i in (0xda8,0xda9,0xe38,0xe39):
        assert vars(old[i])==vars(table[i])
    req=image.word(L['CharacterSelect.alt_req_table']+59*4)
    nested=struct.unpack_from('>H',image.data,req+2)[0]
    assert nested==len(table)-1 and table[nested].idx==b'\x0e\x39'*111
    assert table[nested].data==table[0xe38].data
    assert image.word(L['CharacterSelect.alt_malloc_table']+59*4)==0x2e5d0
    tests=[]
    for screen in (0x10,0x34):
        f=NativePreviewFiles(image,L,screen)
        if screen==0x10:f.initialize()
        f.decompressions.clear()
        f.dma_reads.clear()
        assert f.load(59,0)
        addresses={offset for offset,_,_ in f.decompressions+f.dma_reads}
        def loaded(i):
            off=struct.unpack_from('>I',image.data,f.table_start+i*12)[0]&0x7fffffff
            return f.data_start+off in addresses
        assert loaded(0xda8) and loaded(0xda9) and loaded(0xe39)
        assert loaded(nested)==(screen==0x10)
        assert loaded(0xe38)==loaded(0xe45)==(screen==0x34)
        tests.append(dict(screen=screen,both_models=True,entry=loaded(0xe45)))
    write(OUT/'preview.json',dict(sha256=sha,nested=nested,tests=tests))
    child('late-menu-allocations',['-m','unittest','-v',
        'tests.test_css_preview_runtime.CssPreviewRuntimeTests.test_01_native_cache_plus_late_ui_allocations_fit_all_captured_baselines'],FROZEN)

def release():
    # The throw test defaults to R44. Point its data reads to these exact
    # source packages and keep its assertions and native callback path.
    import check_throw_release as test
    roots=sources()
    source=Path(test.__file__).read_text()
    line="case.package = WORK / 'extra_characters' / name"
    assert source.count(line)==1
    test.roots=roots
    exec(compile(source.replace(line,"case.package = roots[name][0]"),test.__file__,'exec'),vars(test))
    test.OUT=OUT
    # The reference test uses the old Achilles timing. Read A10's authored
    # release markers and damage directly from the pinned animation manifest.
    manifest=read(roots['Achilles'][0]/'source-manifest.json')
    for slot in ('GRAB','THROW_F','THROW_B'):
        timing=dict(manifest['animations'][slot]['markers'])
        move=test.achilles.RECOVERY[slot]
        move['duration']=timing['END']
        if slot=='GRAB':
            move.update(on=timing['SEARCH_ON'],off=timing['SEARCH_OFF'])
        else:
            move.update(release=timing['RELEASE'],damage=manifest['throw_descriptors'][slot][1])
    for slot in ('GRAB','THROW_F','THROW_B'):
        timings=read(roots['DrMundo'][0]/'source-manifest.json')['animations'][slot]['markers']
        move=test.mundo.GRABS[slot]
        move['duration']=timings['END']
        if slot=='GRAB':move.update(on=timings['SEARCH_ON'],off=timings['SEARCH_OFF'])
        else:move.update(release=timings['RELEASE'])
    # The revised throw scripts also issue voice cues. Audio device I/O
    # is outside this fixture, as in the full native match check.
    load_case=test.load_case
    def with_audio_boundary(*args):
        case=load_case(*args)
        fixture=case.fixture
        def ready(*a,**kw):
            cpu=fixture(*a,**kw)
            if args[0]=='DrMundo':
                # Original arc-sine coefficients for M09's shoulder roll.
                cpu.map(0x8003e300,case.rom.data[0x3ef00:0x3f100])
                cpu.map(0x801311a0,bytes(32))
            cpu.map(L['Accessibility.ParamMakeEffect.gobj'],bytes(4))
            for service in (0x800269C0,0x800EABDC):  # audio and effect creation
                cpu.traps[service]=lambda q:q.r.__setitem__(2,0)
            return cpu
        case.fixture=ready
        return case
    test.load_case=with_audio_boundary
    # Only A10 and M09 still use custom wait_interrupt_ callbacks.
    # The N56 pair instead runs the native common controller in ring().
    rows=[]
    for name,module,suite in [('Achilles',test.achilles,test.achilles.AchillesRecoveryCompiledTests),
                              ('DrMundo',test.mundo,test.mundo.MundoGrabRuntimeTests)]:
        case=test.load_case(name,module,suite,info,L)
        for facing in (1,-1):
            for back in (True,False):
                rows.append(test.exercise(name,module,case,facing,back))
    assert len(rows)==8
    write(OUT/'release.json',dict(rom=sha,rows=rows,passed=True))

def unit():
    # Run the reference source regressions against their pinned R44 manifests.
    ninja=FROZEN
    suites=['tests.test_ninja_'+part for part in ('standing','gait','gait_acting','body','alpha_edge')]
    log=child('unit',['-m','unittest',*suites,'tests.test_scorpion_hellfire','-v'],ninja)
    assert re.search(r'^Ran 22 tests in .*\n\s*OK$',log,re.M)

def scorpion():
    from check_throw_pair import play
    trace=play(OUT,'Scorpion',10,120,'back',jump_at=0)
    assert trace['passed'] and trace['rom']==sha
    assert trace['roster']==[int(ids['SCORPION'],16),10,0,8] and trace['opponent_jump_tick']==0
    assert all(p['air'] and not p['held'] and not p['catch'] for p in trace['movement'][-1][:2])
    write(OUT/'Scorpion-jump-back.json',trace)

def spear():
    # Reuse the N56 countdown test with the merged ROM, without invoking
    # its standalone image builder or writing into the N56 release.
    from types import SimpleNamespace
    import tests.test_scorpion_spear_runtime as P
    from scripts.ninja_rebuild.combo_package import OPENING
    path=ROOT/'scripts/ninja_rebuild/combo_checks.py'
    source=path.read_text()
    timeline=source[source.index('def timeline('):source.index('def paired(')]
    image=CssRom(R)
    native=P.CompiledRom.offset
    P.CompiledRom.offset=staticmethod(lambda a: image.offset(a) if 0x80400000<=a<0x80800000 else native(a))
    env=dict(P=P,labels=L,rom=R,OPENING=OPENING)
    exec(compile(timeline,str(path),'exec'),env)
    rows=env['timeline'](SimpleNamespace(own_id=int(ids['SCORPION'],16)),12)
    assert len(rows)==10 and OPENING==28
    write(OUT/'spear.json',dict(rom=sha,cases=rows))

def ring():
    # N56 switched to the common native throw controller. Use its own
    # fixtures with R45's image, labels, relocated Main and fighter IDs.
    from types import SimpleNamespace
    sys.path.insert(0,str(ROOT/'scripts/ninja_rebuild'))
    sys.argv.append('combo')
    import ring_checks as test
    test.rom=R
    test.labels=L
    image=CssRom(R)
    table=compiled_file_table(image)
    resident=test.AnchorRom.offset
    test.AnchorRom.offset=staticmethod(lambda a: image.offset(a) if 0x80400000<=a<0x80800000 else resident(a))
    both=[]
    for name in ('Scorpion','SubZero'):
        package=A/'n56/workspace/extra_characters'/name
        base=L['Character.'+name.upper()+'_character_struct']
        kind=image.fighter_id(base)
        assert kind==int(ids[name.upper()],16)
        main=bytes(table[image.word(base)].extract('data'))
        attrs=image.word(base+0x60)
        hook=image.word(L['Character.on_action_changed.table']+4*kind)
        prefix='Scorpion.' if name=='Scorpion' else ''
        assert hook==L[prefix+name+'Grabs.on_action_changed_']
        both.append(SimpleNamespace(name=name,labels=L,package=package,own_id=kind,struct=base,
                    attrs=attrs,size=struct.unpack_from('>f',main,attrs)[0],ice=name=='SubZero',
                    main=main,table=table,profile=read(package/'profile.json'),hook=hook))
    rows=[]
    for i,x in enumerate(both):
        actor=test.actor(x)
        assert test.miss(actor)
        for k,other in enumerate([both[1-i],None,x]):
            for facing in (1,-1):
                for back in (False,True):
                    result=test.grip(actor,other,facing,back,(1.,.5,2.)[k],len(rows)%4)
                    rows.append(dict(actor=x.name,**result))
    assert len(rows)==24
    write(OUT/'ring.json',dict(rom=sha,rows=rows,passed=True))

def matchup():
    """Dream Land, Dragonite vs. Mundo with Mario and Kirby on the other ports."""
    from check_throw_pair import prepare
    q,run,actors,actual=prepare(OUT,'Dragonite',int(ids['DRMUNDO'],16),180,1)
    assert actual==sha
    def frame():
        run(0x8000A5E4)
        players=[]
        for obj,fp in actors:
            assert q.read(obj+0x84)==fp
            top=q.read(obj+0x74)
            players.append(dict(kind=q.read(fp+8),action=q.read(fp+0x24),air=q.read(fp+0x14c),
                                percent=q.read(fp+0x2c),x=q.float_at(top+0x1c),y=q.float_at(top+0x20)))
        return players
    for n in range(30):
        before=frame()
        if n>=2 and all(not p['air'] for p in before[:2]):break
    assert all(not p['air'] and p['action']==10 for p in before[:2]),before
    assert all(p['percent']==0 for p in before)
    print('Standing',before[:2],flush=True)
    for obj,fp in actors:run(0x800E7F68,obj)
    # Invoke the native up-smash setter. Let the scene run contact and damage.
    run(0x801505F0,actors[0][0])
    assert q.read(actors[0][1]+0x24)==0xcf
    frames=[]
    for tick in range(1,25):
        row=frame()
        frames.append(row)
        if row[1]['percent']:break
    write(OUT/'matchup.json',dict(rom=sha,before=before,move='USMASH',frames=frames))
    assert frames[-1][1]['percent'] in (18,19,20,21),frames[-1]
    assert all(p['percent']==0 for i,p in enumerate(frames[-1]) if i!=1)
    print('Hit',tick,frames[-1][:2])

def run(keys):
    if len(keys)!=1:
        raise SystemExit('Supply one check per process so scoped fixtures do not share imports')
    for key in keys:
        print(time.ctime(),'Checking',key,flush=True)
        globals()[key]()
        (OUT/(key+'.ok')).write_text(sha)
        print(time.ctime(),'Passed',key,flush=True)

if __name__=='__main__':
    lease()
    info=read(OUT/'build.json')
    sha=info['rom_sha256']
    ids=info['packages']
    assert sha==digest(R) and info['symbols_sha256']==digest(S)
    L=symbols(S)
    assert compiled_fighter_count(L)==131
    run(sys.argv[1:])
