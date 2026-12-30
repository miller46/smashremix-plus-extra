"""Qualify R54 against local historical captures and the five incoming fighters."""
from functools import partial
import hashlib
import os
import shutil
import sys

from release import (C, D, E, W, A, ROOT, NAME, ROM, HOSTS, TREES, R53, CARTRIDGE,
                     b, m, clippy, digest, read, write, verify_manifest)

BASE = A/'recovery-r53'
SLOTS = 137


def gates():
    previous = read(BASE/'candidate/qualification.json')
    assert previous['passed'] and len(previous['gates']) == 33
    first = ['boot','files','payloads','portraits','clippy','new-previews','preview','heap',
             'dispatch','tag','queues','pressure','dragon','scene','mixed']
    return list(dict.fromkeys(first+previous['gates']+['Hulk','Cartman','Optimus','EarthwormJim']))


def file_bank(sha):
    """Verify every raw file, relocation list and index after assembly."""
    from SSB import NALE, NALEnum, N64, fetch
    import struct
    raw = (W/'smashremix/roms/original_extra.z64').read_bytes()
    final = (C/ROM).read_bytes()
    image = N64(final)
    table = fetch(image,NALE[0][1][0])
    count = image.getASMvalue(*NALEnum[0])
    assert count == 9776
    last = table+count*12
    end = last+12+(struct.unpack_from('>I',final,last)[0] & 0x7fffffff)
    assert 0 < table < 0x3e7ffff < end <= len(raw)
    assert raw[table:end] == final[table:end]
    return dict(rom=sha,passed=True,count=count,start=hex(table),end=hex(end),
                sha256=hashlib.sha256(final[table:end]).hexdigest())


def check(key):
    import fixtures
    fixtures.install(key)
    meta = read(C/'build.json')
    sha = meta['rom_sha256']
    assert digest(C/ROM) == sha and digest(C/'symbols.log') == meta['symbols_sha256']
    ids = {n:int(meta['packages'][n.upper()],16) for n in TREES}
    if key == 'files':
        result = file_bank(sha)
    elif key == 'clippy':
        from scripts.clippy.probe import verify
        result = verify(W,C,SLOTS,ids['Clippy'])
        result['cpu'] = clippy.cpu_checks(C,SLOTS)
        assert len(result['cpu']['cases']) == 7
    elif key == 'new-previews':
        from tests.blitz_mips import symbols
        from tests.test_css_preview_runtime import CssRom
        from scripts.rodman.foundation.audit import preview
        image,labels = CssRom(C/ROM),symbols(C/'symbols.log')
        result = dict(rom=sha,passed=True,loads={n:preview(image,labels,k) for n,k in ids.items()})
    elif key == 'scene':
        from scripts.clippy.scene import play
        result = play(C)
    elif key in TREES or key == 'mixed':
        from matches import play
        result = play(key,meta,ids)
    else:
        if key == 'boot':
            # R45 through R53 booted from 68 MiB. R54's injected files
            # occupy that region, moving the pinned DMA start to 72 MiB.
            import verify_roster_r45 as checks
            m.adapt(checks,'boot',{'0x04400000':'0x04800000','0x3C040440':'0x3C040480'})
        if key == 'portraits':
            # Bytes outside the five bitmap payloads must match R53, including
            # all the stock portraits, sizes, and relocation pointers.
            p = bytearray((W/'scripts/0A05.bin').read_bytes())
            q = (BASE/'workspace/scripts/0A05.bin').read_bytes()
            for offset in HOSTS.values():
                tile = slice(offset+0x50,offset+0x850)
                assert p[tile] != q[tile]
                p[tile] = q[tile]
            assert p == q
        if key == 'dragon':
            clippy.clippy_idle(W)
        teams = [[[136],[135],[134],[133]],
                 [[ids['Hulk'],ids['Clippy']],[ids['Cartman'],ids['Hulk']],
                  [ids['Optimus'],ids['Cartman']],[ids['EarthwormJim'],ids['Optimus']]]]
        m.adapt = partial(clippy.adjust,slots=SLOTS,hosts=HOSTS.values(),extra_teams=teams)
        import qualify
        qualify.check(key)
        return
    assert result['passed'] and result['rom'] == sha
    write(C/(key+'.json'),result)
    (C/(key+'.ok')).write_text(sha)


def verify_inputs():
    previous = BASE/'candidate'
    parent = read(previous/'qualification.json')
    assert parent['rom'] == digest(ROOT/'Playtest'/parent['release'])
    assert digest(previous/'sources.json') == R53
    packages = read(C/'sources.json')
    assert {n:p for n,p in packages.items() if n not in TREES} == read(previous/'sources.json')
    assert len(packages) == 40
    for name,files in packages.items():
        disk = b.inventory(E/name)
        assert all(files.get(rel) == h for rel,h in disk.items()),name
        assert all(rel in disk or rel.endswith(('.json','.blend')) for rel in files)
        if name in TREES and name != 'Clippy':
            verify_manifest(name,files)
    return parent,packages


def publish():
    b.lease()
    b.delay()
    info = read(C/'build.json')
    sha = digest(C/ROM)
    assert sha == CARTRIDGE == info['rom_sha256']
    for key in gates():
        assert (C/(key+'.ok')).read_text() == sha,key
    for key,file in [('inputs','sources.json'),('symbols','symbols.log'),('file_definitions','File.asm')]:
        assert digest(C/file) == info[key+'_sha256']
    parent,packages = verify_inputs()
    ids = {n:info['packages'][n.upper()] for n in packages}
    layout = read(C/'sram-layout.json')
    assert layout == read(W/'build/sram-layout.json')
    assert layout['profile'] == 'banked96' and layout['identity_subject']['fighter_slots'] == SLOTS
    assert layout['identity_SHA256'] != parent['save_layout']
    ordered = layout['identity_subject']['ordered_extra_roster']
    assert set(ordered) == set(ids)
    assert [int(ids[n],16) for n in ordered] == list(range(0x4d,0x4d+40))
    boot = read(C/'boot.json')
    assert boot['offline_boot_checks_passed'] and boot['rom_sha256'] == sha
    assert (C/'Project64.rdb').read_text().startswith('[{crc1}-{crc2}-C:{country}]'.format(**boot))
    assert file_bank(sha) == read(C/'files.json')
    order = read(C/'portraits.json')['bonus_order']
    assert set(order) == set(parent['bonus_order']) | {n.upper() for n in TREES}
    assert sorted(order.values()) == list(range(1,46))
    old = parent['bonus_order']
    assert [n for n in sorted(order,key=order.get) if n in old] == sorted(old,key=old.get)
    anim = read(C/'payloads.json')['animations']
    assert all(anim[n] == (48 if n == 'Clippy' else 62) for n in TREES)
    dispatch = read(C/'dispatch.json')
    assert len(dispatch['slots']) == SLOTS and not dispatch['affected']
    teams = read(C/'tag.json')['rows']
    assert len(teams) == 13 and all(t['completed'] for t in teams)
    for key in ('clippy','new-previews','scene','mixed','Hulk','Cartman','Optimus','EarthwormJim'):
        report = read(C/(key+'.json'))
        assert report['passed'] and report['rom'] == sha,key
    receipt = dict(passed=True,version='R54',release=NAME,rom=sha,bytes=(C/ROM).stat().st_size,
                   parent=parent['rom'],trees=TREES,extras=ids,fighter_slots=SLOTS,gates=gates(),
                   bonus_order=order,save_layout=layout['identity_SHA256'],sram_identity=layout['identity_u64'],
                   manual_emulator=None,manual_N64=None)
    write(C/'qualification.json',receipt)
    target = ROOT/'Playtest'/NAME
    if not target.exists():
        temp = target.with_suffix('.partial')
        with (C/ROM).open('rb') as src,temp.open('xb') as dst:
            shutil.copyfileobj(src,dst)
        assert digest(temp) == read(C/'qualification.json')['rom']
        temp.rename(target)
    assert digest(target) == sha
    print(target,sha,len(gates()),'checks passed')
