"""Apply the existing compiled ball cases to a verified foundation capture."""
import json
import os
from pathlib import Path
import struct
import sys
import unittest

ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human')]
from build import sha
from tests import test_rodman_signatures as ball


def read(p):return json.loads(p.read_bytes())


def run(dest):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    capture=read(dest/'build.json')
    assert capture==read(dest/'checks.json')['build']
    pkg=dest/'Rodman'
    assert {p.relative_to(pkg).as_posix():sha(p) for p in pkg.rglob('*') if p.is_file()}==read(dest/'sources.json')
    rom=dest/capture['rom']
    sym=dest/'logfile.log'
    assert sha(rom)==capture['rom_sha256'] and sha(sym)==capture['symbols_sha256']

    # The old fixture loader insists on a historical source manifest. The
    # new package carries its own verified source, rig and display addresses.
    class FoundationBall(ball.RodmanCompiledTests):
        __unittest_skip__=False
        @classmethod
        def setUpClass(cls):
            cls.rom=ball.CompiledRom(rom)
            cls.labels=ball.symbols(sym)
            character=cls.labels['Character.RODMAN_character_struct']
            cls.own_id=cls.rom.fighter_id(character)
            assert cls.own_id==int(capture['id'],16)
            cls.model_slot=cls.rom.word(character+0x34)
            table=cls.labels['Character.RODMAN_file_table']
            assert table<=cls.model_slot<table+32 and not cls.model_slot%4
            continuation=cls.labels['RodmanBasketball.initial_script_._continue']
            jump=cls.rom.word(continuation)
            assert jump>>26==2
            cls.native_initial=((continuation+4)&0xf0000000)|((jump&0x03ffffff)<<2)
            assert cls.native_initial==cls.rom.word(cls.labels['Character.initial_script.table']+7*4)
            offset=read(pkg/'profile.json')['engine']['attribute_offset']
            cls.attributes=(pkg/'main.bin').read_bytes()[offset:offset+0x348]
            cls.max_jumps=struct.unpack_from('>I',cls.attributes,0x64)[0]
            cls.manifest={'basketball':{'held_display':read(pkg/'foundation.json')['held_display']}}

    subject=FoundationBall
    if (pkg/'rebound.asm').exists():
        from scripts.rodman.foundation.possession import Rebound
        class CourtBall(Rebound,FoundationBall):
            capture_dir=dest
        subject=CourtBall
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(subject)
    with (dest/'basketball.log').open('w') as f:
        result=unittest.TextTestRunner(stream=f,verbosity=2).run(suite)
    print((dest/'basketball.log').read_text()[-1550:])
    expected=13 if subject is FoundationBall else 19
    assert result.wasSuccessful() and not result.skipped and result.testsRun>=expected

if __name__=='__main__':run(ROOT/'artifacts/rodman/foundation'/sys.argv[1])
