"""Fighter-specific MIPS checks. Keep the existing capture fixture and native boundaries."""
import sys,os,json,unittest,struct
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
import test_zangief_signatures as sig
from test_zangief_signatures import FP,O
D=ROOT/'artifacts/zangief/cyclone'
class Specials(sig.ZangiefCompiledTests):
    __unittest_skip__=False
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Same rising physics and lifecycle, now attached to the headbutt.
        cls.labels.update({k.replace('ZangiefSky.','ZangiefLariat.'):v for k,v in list(cls.labels.items()) if k.startswith('ZangiefSky.')})
    def test_compiled_native_grab_and_lariat_hit_group_windows_match_saved_pose_contract(self):
        for move,start,stop,expected in [('spin',8,32,14),('short',8,22,11),('sky',6,18,13)]:
            pc=self.labels['ZangiefMovesData.'+move+'_moveset']
            if self.rom.word(pc)>>26==17:pc+=4
            words=[self.rom.word(pc+i*4) for i in range(26)]
            self.assertEqual(words[0]>>26,6)
            self.assertEqual(words[1]&0xffff,start)
            for i in range(4):
                hit=words[3+i*5]
                self.assertEqual(hit>>26,3)
                self.assertEqual((hit>>5)&255,expected)
            self.assertEqual(words[23]&0xffff,stop-start)
            self.assertEqual(words[24]>>26,6)
            self.assertEqual(words[25],0)
    def test_projectile_gate(self):
        c=self.fixture()
        original=self.labels['Item.FranklinBadge.grant_projectile_immunity_']
        badge=self.labels['Item.FranklinBadge.players_with_franklin_badge']
        c.map(badge,bytes(16))
        c.r[23]=FP;c.r[9]=O
        c.traps[0x800E558C]=lambda m:None
        c.traps[0x800E5508]=lambda m:None
        for status,end in [(0xe6,32),(0xe7,22)]:
            c.write(FP+0x24,status);c.write(FP+0x184,0)
            for t in range(0,end+11):
                c.float_at(O+0x78,t)
                c.run(self.labels['ZangiefSpin.main_'],a0=O)
                for id_,action,held in [(self.own_id,status,0),(self.own_id,10,0),(0,status,0),(0,status,1)]:
                    c.write(FP+8,id_);c.write(FP+0x24,action)
                    c.write(badge+4*c.read(FP+13,1),held);c.r[14]=1;c.r[9]=O
                    c.run(0x800E54F4)
                    expect=held or (action==status and id_==self.own_id and 8<=t<end)
                    self.assertEqual(c.calls[-1][0],0x800E558C if expect else 0x800E5508,(t,id_,action,held))
                c.write(FP+8,self.own_id);c.write(FP+0x24,status)
    def test_ground_travel(self):
        c=self.fixture()
        c.write(FP+0x14c,0);c.write(FP+0x17c,1);c.write(FP+0x1bc,0x4000,2)
        for facing in (1,-1):
            c.write(FP+0x44,facing)
            for axis in (-80,0,80):
                c.write(FP+0x1c2,axis,1)
                c.run(self.labels['ZangiefSpin.physics_'],a0=O,stop_at=0x800D8BB4)
                self.assertEqual(c.float_at(FP+0x60),facing*axis/8)
    def test_touchdown(self):
        for t in (3,6,7,20):
            c=self.fixture()
            c.run(self.label('initial_air_'),a0=O)
            c.float_at(O+0x78,t)
            c.run(self.label('plain_land_'),a0=O)
            self.assertEqual(c.read(FP+0x24),0xe4 if t<=6 else 0xe5)
if __name__=='__main__':
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    out=D/sys.argv.pop(1)
    sig.CONFIG=SimpleNamespace(rom=out/json.loads((out/'build.json').read_bytes())['rom'],symbols=out/'logfile.log')
    unittest.main()
