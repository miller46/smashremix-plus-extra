"""Exercise the compiled common-grab callbacks using the R44 native release fixture."""
import struct
import numpy as np

from tests import test_scorpion_grabs_runtime as grab
from tests.test_css_preview_runtime import CssRom


class GrabImage(CssRom):
    def offset(self, address):
        if 0x80400000<=address<0x80800000:
            return super().offset(address)
        return grab.AnchorRom.offset(address)


class HumanGrab(grab.ScorpionGrabRuntimeTests):
    def label(self,name,scope='ScorpionGrabs'):
        # The fixture reserves a scratch cell for an unrelated effect not installed here.
        if scope=='ScorpionFlame' and name=='epochs':
            return 0x81901000
        assert scope=='ScorpionGrabs'
        return self.labels[self.name+'.'+self.name+'Grabs.'+name]


def exercise(case,facing,back):
    """Hold exit through actual release, clear both links, then enter grab search again."""
    o,fp,v = grab.O,grab.FP,grab.VFP
    slot,action,flag,at,damage = ('THROW_B',170,2,18,9) if back else ('THROW_F',169,1,16,8)
    c = case.fixture(facing=facing)
    case.held(c)
    c.run(c.read(v+0x9E0),a0=grab.V)
    assert c.read(fp+0x24)==0xA8 and c.read(v+0x24)==0xAC
    assert c.read(fp+0x9D8)==0 and c.read(fp+0x9DC)==case.label('wait_interrupt_')
    c.write(fp+0xB18,32)
    c.write(fp+0x1C2,facing*(-80 if back else 80),1)
    c.write(fp+0x1C4,0,1)
    c.run(c.read(fp+0x9DC),a0=o)
    assert c.read(fp+0x24)==action and c.read(v+0x24)==0xBA
    assert c.read(fp+0x9D4)==case.label('throw_main_')
    assert c.read(fp+0x9D8)==c.read(fp+0x9DC)==0
    signals = []
    for tick in range(1,case.tracks[slot][0].duration+1):
        c.float_at(o+0x78,tick)
        c.run(0x800E02A8,a0=o)
        event = c.read(fp+0x184)
        if event:
            signals.append((tick,event))
            case.set_pose(c,slot,tick)
        c.run(c.read(fp+0x9D4),a0=o)
        if c.read(fp+0x24)!=action:
            break
    assert signals==[(at,flag)]
    assert c.percent==[(v,damage)] and len(c.damage)==1
    assert c.damage[0]['lr']==((facing if back else -facing)&0xffffffff)
    assert c.read(fp+0x840)==c.read(v+0x844)==c.read(fp+0x184)==0
    assert c.read(fp+0x24) in (0xA,0xE)
    c.write(fp+0x1C2,0,1)
    case.begin_search(c)
    assert c.read(fp+0x24)==0xA6 and len(c.damage)==1
    return dict(fighter=case.name,action=slot,release=at,damage=damage,facing=facing,next_search=7)


def attach(case,people):
    """Compare each victim scale with the moving right wrist in the native callback.
    The capture animation's TransN is a fixture point. No opponent pose is assumed.
    """
    report = []
    for other,person in people.items():
        for facing in (-1,1):
            for slot,last in [('GRAB_PULL',14),('THROW_F',16),('THROW_B',18)]:
                cpu = case.fixture(facing=facing)
                case.capture_victim(cpu)
                if slot!='GRAB_PULL':
                    cpu.write(grab.FP+0x24,169 if slot=='THROW_F' else 170)
                    cpu.write(grab.VFP+0x24,0xb9 if slot=='THROW_F' else 0xba)
                for i in range(3):
                    cpu.float_at(grab.VTOP+0x40+i*4,person['scale'])
                errors = []
                for tick in range(last+1):
                    case.set_pose(cpu,slot,tick)
                    cpu.run(case.label('victim_physics_'),a0=grab.V)
                    m = grab.matrix([cpu.float_at(grab.VTOP+off+i*4)
                                     for off in (0x30,0x1c,0x40) for i in range(3)])
                    point = m@np.array([cpu.float_at(grab.CHILD+0x1c+i*4) for i in range(3)]+[1])
                    delta = point[:3]-case.actor_world(cpu,12)[:3,3]
                    # Native pull keeps the target on the floor. Both throws attach in XYZ.
                    if slot=='GRAB_PULL':
                        assert abs(cpu.float_at(grab.VTOP+0x20))<.02
                        delta = delta[[0,2]]
                    errors.append(float(np.linalg.norm(delta)))
                    assert m[1,1]/person['scale']>.9999 and cpu.read(grab.FP+0x95c)==grab.HEAVY
                assert max(errors)<.02,(case.name,other,facing,slot,max(errors))
                report.append(dict(fighter=case.name,target_scale=other,slot=slot,facing=facing,
                                   ticks=len(errors),worst_error=max(errors)))
    return report


def test_release(path,labels,table,people,profile,*,paired=False,preview=None):
    image = GrabImage(path)
    result = []
    cases = []
    for name in people:
        case = HumanGrab()
        case.name = name
        case.rom,case.table,case.profile = image,table,profile
        base = labels['Character.'+name.upper()+'_character_struct']
        case.struct,case.own_id = base,image.fighter_id(base)
        # The inherited fixture addresses these two tables by their old names.
        case.labels = dict(labels)
        for suffix in ('_action_array','_param_array'):
            case.labels['Character.SCORPION'+suffix] = labels['Character.'+name.upper()+suffix]
        case.main = bytes(table[image.word(base)].extract('data'))
        case.attrs = image.word(base+0x60)
        case.size = struct.unpack_from('>f',case.main,case.attrs)[0]
        case.tracks = {}
        for action,slot in [(166,'GRAB'),(167,'GRAB_PULL'),(169,'THROW_F'),(170,'THROW_B')]:
            motion = image.word(0x80128DD8+action*20)>>22
            entry = image.word(image.word(base+0x64)+12*motion)
            case.tracks[slot] = grab.decode_tracks(bytes(table[entry].extract('data')),26)
        if paired:
            cases.append(case)
            result.extend(attach(case,people))
            continue
        for facing in (1,-1):
            for back in (False,True):
                result.append(exercise(case,facing,back))
    if paired and preview:
        from paired_view import pairs
        pairs(cases,people,*preview)
    return result
