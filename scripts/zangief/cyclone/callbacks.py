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
    def spin_path(self,facing,axes,normal=(0.,1.)):
        # Exercise the installed status callbacks, including the engine's
        # local-to-world conversion. Material index 0, no push from a rival.
        c=self.fixture()
        c.write(FP+0x14c,0);c.write(FP+0x44,facing)
        c.write(FP+0x1bc,0x4000,2)
        c.float_at(FP+0xf8,normal[0]);c.float_at(FP+0xfc,normal[1])
        row=self.labels['Character.ZANGIEF_action_array']+(0xe6-0xdc)*20
        update,physics=[self.rom.word(row+i) for i in (4,12)]
        self.assertEqual((update,physics),(self.labels['ZangiefSpin.main_'],self.labels['ZangiefSpin.physics_']))
        attr=self.rom.word(self.labels['Character.ZANGIEF_character_struct']+0x60)
        main=(sig.CONFIG.rom.parent/'Zangief/main.bin').read_bytes()
        c.float_at(sig.ATTR+0x24,struct.unpack_from('>f',main,attr+0x24)[0])
        c.run(self.labels['ZangiefSpin.ground_'],a0=O)
        self.assertEqual(c.read(FP+0x24),0xe6)
        path=[]
        for t,axis in enumerate(axes):
            c.float_at(O+0x78,t);c.write(FP+0x1c2,axis,1)
            c.run(update,a0=O)
            c.run(physics,a0=O)
            path.append([c.float_at(FP+0x48),c.float_at(FP+0x4c)])
        return path

    def test_ground_travel(self):
        report={}
        old='ZangiefMovesData.miss_moveset' not in self.labels
        for facing in (1,-1):
            for axis in (-80,0,40,80):
                path=self.spin_path(facing,[axis]*44)
                report[str((facing,axis))]=[round(x,4) for x,_ in path]
                if old:continue
                for t,(x,y) in enumerate(path):
                    self.assertEqual(y,0.)
                    if t<32:self.assertEqual(x,axis*3/16 if 8<=t else 0.,(t,facing,axis))
                self.assertEqual(path[-1][0],0.)
            if old:continue
            axes=[0]*8+[11,-11,12,-12,-80,80,0,127,-128]
            for axis,(x,y) in zip(axes,self.spin_path(facing,axes,(.6,.8))):
                speed=0 if abs(axis)<12 else max(-80,min(80,axis))*3/16
                self.assertAlmostEqual(x,.8*speed,places=4)
                self.assertAlmostEqual(y,-.6*speed,places=4)
        (sig.CONFIG.rom.parent/'steering.json').write_text(json.dumps(report,indent=2))
    def test_miss_cue(self):
        if 'ZangiefMovesData.miss_moveset' not in self.labels:
            self.assertLess(int(sig.CONFIG.rom.parent.name[1:3]),10)
            return
        w=self.rom.word
        start=self.labels['ZangiefMovesData.start_moveset']
        miss=self.labels['ZangiefMovesData.miss_moveset']
        # Air miss is wait, effort voice, end. The ground search clears before
        # the same effort voice. Neither changes the successful carry sound.
        self.assertEqual(w(miss),0x0400000a)
        self.assertEqual(w(miss+4)>>26,17)
        self.assertEqual(w(miss+8),0)
        self.assertEqual(w(miss-8),w(miss+4))
        self.assertEqual(w(miss-12)>>26,6)
        self.assertEqual(w(miss-16),0x04000004)
        self.assertIn(0x04000006,[w(start+4*i) for i in range(5)])
        self.assertNotEqual(w(self.labels['ZangiefMovesData.hold_moveset']+8),w(miss+4))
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
