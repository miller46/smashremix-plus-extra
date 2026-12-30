"""Preserve the roster gates and extend bounds, portrait and Tag Team cases."""
from scripts.clippy.roster import C,W,ROM,read,write,digest,m,A,D,R51,ROOT
import shutil,sys


def adjust(module,key,changes,*,slots=133,hosts=(0x2cfd8,),extra_teams=()):
    # The original table had 132 slots, 30 distinct custom tiles, and
    # 40 bonus entries. Each added fighter owns one of the reused flashes.
    assert slots == 132+len(hosts)
    changes=dict(changes)
    if key in ('verify','dispatch','heap'):
        assert changes['==131']=='==132'
        changes['==131']=f'=={slots}'
    elif key=='data_screen':
        for old,new in list(changes.items()):
            if 'limit=132' in new:
                limits=','.join(map(str,range(131,slots+1)))
                changes[old]=new.replace('limit=132',f'limit={slots}').replace('131,132,255',limits+',255')
    elif key=='queue_cases':
        old,=changes
        assert changes[old].endswith(']')
        changes[old]=changes[old][:-1]+''.join(f',({i<<24},{i})' for i in range(132,slots))+']'
    elif key=='tag':
        old,=changes
        changes[old]+=', [[132],[131],[130],[129]], [[int(ids["CLIPPY"],16),8],[8,int(ids["CLIPPY"],16)],[a,b],[k,c]]'
        for teams in extra_teams:
            changes[old]+=', '+repr(teams)
    elif key=='payloads':
        changes["'0x80','0x81','0x82'"]=','.join(repr(hex(i)) for i in range(slots-3,slots))
    elif key=='portraits':
        shared=tuple(hosts)+(0x2e090,0x2f148)
        refs=shared+tuple(offset+0x860 for offset in shared)
        bonus=40+len(hosts)
        changes.update({'==28':f'=={30+len(hosts)}',"bonus_chars'],39":f"bonus_chars'],{bonus}",'==39':f'=={bonus}',
            '0x30208,':f'0x30208,*{shared!r},',
            'ref<0x312c0':f'ref<0x312c0 and ref not in {refs!r}',
            "        pix,w,h=get_image_data(W/'extra_characters'/src/'portrait.png')":"""        if n=='Clippy':
            assert ref==0x2d838
            art,w,h=get_image_data(W/'extra_characters/Clippy/stock_icon_0.png')
            pix=[(0,0,0,0)]*1024
            for y in range(h):
                for x in range(w):
                    for j in range(3):
                        start=(y*3+1+j)*32+x*3+4
                        pix[start:start+3]=[art[y*w+x]]*3
            h=32
        else:
            pix,w,h=get_image_data(W/'extra_characters'/src/'portrait.png')"""})
    return original(module,key,changes)


original=m.adapt


def cpu_checks(C=C,count=133):
    """Replay the captured decision with the candidate's code, IDs and AI tables."""
    from scripts.cpu_attack_slots import replay as test
    from tests.test_css_preview_runtime import CssRom
    image=CssRom(C/ROM)
    symbols=test.symbols(C/'symbols.log')
    ramfile=test.CASE/'dfe40000.ram'
    assert digest(ramfile)=='3377cb7a0a03c94e9ccedd92f8802d88f1a540c87588709b61d0d207f51e08bf'
    ram=bytearray(ramfile.read_bytes())
    # Preserve Jack's fighter objects, target positions, RNG and stack.
    # Replace the executable selector and the relocated expansion segment.
    lo,hi=0x80132000,0x80135000
    ram[lo-test.BASE:hi-test.BASE]=image.data[lo-test.DELTA:hi-test.DELTA]
    end=symbols['custom_heap']
    assert 0x80400000<end<0x80800000
    ram[0x400000:end-test.BASE]=image.block(0x80400000,end-0x80400000)
    tables=test.attack_tables(ram,symbols,count)
    # Supply the exact compiled stack offsets to the replay helper, which
    # uses this map to enable its postconditions for the repaired version.
    offsets={}
    for pc in (0x801337C0,0x801338A0,0x801339E0,0x801339FC,0x80133A0C,
               0x80133B1C,0x80133E68,0x80133E50,0x80133E60):
        offsets[pc+3]=image.data[pc-test.DELTA+3]
        assert offsets[pc+3]==(0xa8 if pc in (0x80133e50,0x80133e60) else 0xac)
    ids=read(C/'build.json')['packages']
    rows=[]
    for name in ('KEN','RYU'):
        cases=[(10,25),(9,3),(9,5)]
        if name=='RYU':cases.append((10,26))
        for level,steps in cases:
            row=test.replay(ram,symbols,offsets,int(ids[name],16),level,steps,wide=steps==26)
            assert 'routine' in row and 'address' not in row
            rows.append(row)
    return dict(**tables,cases=rows)


def clippy_idle(W):
    # Clippy's idle moves the clip as a unit. Require its complete
    # animation and joint layout rather than inferring a missing pose.
    folder=ROOT/'scripts/dragonite/stadium'
    sys.path[:0]=[str(folder),str(ROOT/'tests')]
    import roster as opponents
    assert opponents.__file__==str(folder/'roster.py')
    opponents.clippy_idle=(W/'extra_characters/Clippy/animations/ReviveWait.bin').read_bytes()
    m.adapt(opponents,'roster',{'            assert len(tracks)>2':"""            if name=='CLIPPY':
                assert blob==clippy_idle and len(joints)==25 and flags==0
                assert set(tracks)=={2} and scripts==[None,None,96]+[None]*21
                assert any(np.ptp(values)>0 for values in tracks[2].values())
            else:
                assert len(tracks)>2"""})


def check(key):
    sha=read(C/'build.json')['rom_sha256']
    assert sha==digest(C/ROM)
    if key in ('clippy','scene'):
        if key=='clippy':
            from scripts.clippy.probe import verify
            result=verify(W,C,133)
            result['cpu']=cpu_checks()
        else:
            from scripts.clippy.scene import play
            result=play(C)
        assert result['passed'] and result['rom']==sha
        write(C/(key+'.json'),result)
        (C/(key+'.ok')).write_text(sha)
        return
    if key=='portraits':
        old=A/read(C/'parent.json')['folder']/'workspace/scripts/0A05.bin'
        p=(W/'scripts/0A05.bin').read_bytes()
        q=old.read_bytes()
        assert len(p)==len(q) and p[:0x2d028]==q[:0x2d028] and p[0x2d828:]==q[0x2d828:]
    if key=='dragon':
        clippy_idle(W)
    if key=='motion':
        # The R51 motion regression compares the revised clips with their
        # original R50 poses. The Clippy build imports the finished clips.
        source=R51/'baseline'
        pins=read(source/'sources.json')
        for name in ('DrMundo','Stout'):
            for file in (source/name/'animations').glob('*.bin'):
                rel=file.relative_to(source)
                target=D/'baseline'/rel
                target.parent.mkdir(parents=True,exist_ok=True)
                if not target.exists():shutil.copyfile(file,target)
                assert digest(target)==pins[name][file.relative_to(source/name).as_posix()]
    m.adapt=adjust
    import qualify
    qualify.check(key)
