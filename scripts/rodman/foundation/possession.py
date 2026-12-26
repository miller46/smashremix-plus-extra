"""P5 projectile callbacks. Trap only stage geometry and named engine services."""
import math,struct
import json
from tests.test_rodman_signatures import WP, WOBJ, FP, GOBJ, HAND, float_word

SWEEP=0x800DA034
TERMINAL=0x80167C04
FLOOR_PROC=0x80167A8C
FIRST=0x27C

class Rebound:
    def test_flat_miss_through_removal(self):
        # Use the real constructor arguments, lifetime, gravity, spin, floor
        # switch and termination. Object allocation and a level floor are fixtures.
        c=self.fixture()
        # Use the exported lower map extent of this dunk, including the larger court ball.
        raw=(self.capture_dir/'Rodman/basketball.bin').read_bytes()
        clearance=-struct.unpack_from('>h',raw,64+0x20)[0]
        self.assertEqual(-struct.unpack_from('>h',raw,0x20)[0],clearance)
        self.assertGreater(clearance,0)
        c.write(WP+0x18,1)
        def position(cpu):
            for offset,value in ((0,0),(4,1450),(8,0)):
                cpu.float_at(cpu.r[5]+offset,value)
        def spawn(cpu):
            self.assertEqual(cpu.r[5],self.label('dunk_projectile'))
            cpu.write(WP+FIRST,self.rom.word(cpu.r[5]+0x18))
            cpu.write(WP+0x104,12)
            cpu.r[2]=WOBJ
        c.traps[0x800EDF24]=position
        c.traps[0x801655C8]=spawn
        c.r[5]=1
        c.run(self.label('fire_'),a0=GOBJ)
        x,y=0,1450
        points=[[x,y,12]]
        for t in range(1,76):
            c.run(self.label('ball_main_'),a0=WOBJ)
            if c.r[2]:break
            x+=c.float_at(WP+0x20)
            y+=c.float_at(WP+0x24)
            floor=y<=clearance
            y=max(y,clearance)
            end=self.sweep(c,0x800 if floor else 0)
            points.append([x,y,c.read(WP+0x104)])
            if end:break
        self.assertTrue(end)
        self.assertLess(t,75)
        touches=[i for i,(_,height,_) in enumerate(points) if height==clearance]
        self.assertEqual(len(touches),2)
        self.assertEqual(touches[-1],t)
        self.assertTrue(all(damage==(12 if i<touches[0] else 4) for i,(_,_,damage) in enumerate(points)))
        self.assertTrue(208<max(row[1] for row in points[touches[0]:])-clearance<238)
        (self.capture_dir/'arc.json').write_text(json.dumps(dict(points=points,touches=touches,clearance=clearance,
            fixture='1450-unit release over flat ground, horizontal origin at the ball'),indent=1))

    def seed(self,c,obj=WOBJ,wp=WP,vx=18,vy=-70,life=54):
        c.write(obj+0x84,wp)
        c.write(wp+FIRST,self.rom.word(self.label('dunk_projectile')+0x18))
        c.float_at(wp+0x20,vx)
        c.float_at(wp+0x24,vy)
        c.write(wp+0x268,life)
        c.write(wp+0x104,12)
        c.write(wp+0x12C,270)

    def sweep(self,c,mask=0,obj=WOBJ,wp=WP):
        first=c.read(wp+FIRST)!=TERMINAL
        calls=[]
        def stage(cpu):
            proc=FLOOR_PROC if first else 0x80167B8C
            self.assertEqual(tuple(cpu.r[4:8]),(wp+0x2C,proc,obj,0))
            calls.append(proc)
            cpu.write(wp+0x82,mask,2)
            cpu.write(wp+0x86,mask,2)
            cpu.r[2]=int(bool(mask & 0x800) if first else bool(mask))
        c.traps[SWEEP]=stage
        c.run(c.read(wp+FIRST),a0=obj)
        self.assertEqual(len(calls),1)
        return c.r[2]

    def test_native_reflector_changes_flight_and_keeps_lifetime(self):
        # Same native reflector contract as the original case. The dunk alone
        # uses a new first-contact callback before switching back to terminal.
        for name,offset,callback in [('pass_projectile',0,TERMINAL),('dunk_projectile',64,self.label('dunk_map_'))]:
            desc=self.label(name)
            self.assertEqual(self.rom.word(desc+0xC),offset)
            self.assertEqual(self.rom.word(desc+0x18),callback)
            self.assertEqual(self.rom.word(desc+0x2C),0x80168A14)
        for phase in ('pass','before','after'):
            cpu=self.fixture()
            self.seed(cpu,life=75)
            if phase=='pass':
                cpu.float_at(WP+0x20,55)
                cpu.float_at(WP+0x24,10)
                cpu.write(WP+FIRST,TERMINAL)
            if phase=='after':self.assertEqual(self.sweep(cpu,0x800),0)
            v=cpu.float_at(WP+0x20)
            callback=cpu.read(WP+FIRST)
            cpu.write(WP+8,GOBJ)
            cpu.write(FP+0x44,-1)
            cpu.write(FP+0x850,HAND)
            cpu.traps[0x8001863C]=lambda c:c.f.__setitem__(0,float_word(math.atan2(c.float_at(WP+0x24),c.float_at(WP+0x20))))
            cpu.run(0x80168A14,a0=WOBJ)
            self.assertEqual(cpu.float_at(WP+0x20),-v)
            self.assertEqual(cpu.read(WP+0x268),75)
            self.assertEqual(cpu.read(WP+FIRST),callback)

    def test_floor_only_once_in_either_direction(self):
        for facing in (1,-1):
            c=self.fixture()
            self.seed(c,vx=facing*18)
            self.assertEqual(self.sweep(c),0)
            self.assertEqual(c.read(WP+0x104),12)
            self.assertEqual(c.read(WP+0x12C),270)
            self.assertEqual(self.sweep(c,0x800),0)
            self.assertEqual(c.read(WP+FIRST),TERMINAL)
            self.assertEqual(c.float_at(WP+0x24),18.75)
            self.assertEqual(c.float_at(WP+0x20),6.75*facing)
            self.assertEqual([c.read(WP+x) for x in (0x104,0x12C,0x130,0x138,0x268)],[4,68,45,20,54])
            self.assertEqual(self.sweep(c),0)
            self.assertEqual(self.sweep(c,0x800),1)

    def test_walls_ceilings_corners_and_non_descending_contacts_end(self):
        for mask,vy in [(1,-70),(0x20,-70),(0x400,-70),(0x801,-70),(0x820,-70),
                        (0xc00,-70),(0x800,8),(0x800,0)]:
            c=self.fixture()
            self.seed(c,vy=vy)
            self.assertEqual(self.sweep(c,mask),1,(mask,vy))
            self.assertEqual(c.read(WP+0x104),12)

    def test_two_instances_and_expiration_after_owner_is_gone(self):
        c=self.fixture()
        obj2,wp2=0x81009000,0x8100a000
        self.seed(c,life=1)
        self.seed(c,obj2,wp2,vx=-18)
        c.write(WP+8,0)
        c.write(wp2+8,0)
        self.assertEqual(self.sweep(c,0x800),0)
        self.assertEqual(c.read(wp2+0x104),12)
        self.assertEqual(c.read(wp2+FIRST),self.label('dunk_map_'))
        c.run(self.label('ball_main_'),a0=WOBJ)
        self.assertEqual(c.r[2],1)
        self.assertEqual(self.sweep(c,0x800,obj2,wp2),0)
        self.assertEqual(c.float_at(wp2+0x20),-6.75)
        self.assertEqual(c.read(wp2+0x268),54)

    def test_hit_shield_setoff_and_absorb_are_terminal(self):
        for name in ('pass_projectile','dunk_projectile'):
            desc=self.label(name)
            for off in (0x1c,0x20,0x24,0x28,0x30):
                cb=self.rom.word(desc+off)
                self.assertEqual(cb,self.label('remove_'))
                c=self.fixture()
                c.run(cb,a0=WOBJ)
                self.assertEqual(c.r[2],1)

    def test_native_floor_processor_sets_only_floor_contact(self):
        # Enter the actual processor passed into the native sweep above.
        for floor in (False,True):
            c=self.fixture()
            data=WP+0x2c
            c.r[5]=WOBJ
            c.r[6]=0
            for fn in (0x800DB838,0x800DC3C8,0x800DCF58):
                c.traps[fn]=lambda cpu:cpu.r.__setitem__(2,0)
            c.traps[0x800DD578]=lambda cpu:cpu.r.__setitem__(2,int(floor))
            seen=[]
            def landing(cpu):
                seen.append('land')
                cpu.write(data+0x5a,0x800,2)
            c.traps[0x800DD59C]=landing
            c.traps[0x800D9F84]=lambda cpu:seen.append('adjust')
            c.run(FLOOR_PROC,a0=data)
            self.assertEqual(c.r[2],int(floor))
            self.assertEqual(seen,['land','adjust'] if floor else [])
