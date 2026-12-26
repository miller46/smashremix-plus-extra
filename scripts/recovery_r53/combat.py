"""Read R53 event timing and exercise rapid jab input, release and short targets."""
from build import D,C,BASE,E,ROOT,b,read,write,ROM,digest
import sys, struct
sys.path.insert(0,str(ROOT/'tests'))
from scripts.contact_r52 import audit
from tests.blitz_mips import Mips
from tests.test_css_preview_runtime import CssRom
from tune import plan
import numpy as np


def taps(scan):
    image,L=scan.rom,scan.labels
    scan.start('ACHILLES')
    hook=image.word(L['Character.on_action_changed.table']+4*scan.ids['ACHILLES'])
    assert hook==L['AchillesGrabs.on_action_changed_']
    fid,cmd,flags=scan.route(0xdc)
    assert cmd==L['AchillesFlurry.stab'] and scan.route(0xbf)[0]==fid and flags==1
    assert image.word(scan.extra+4)==L['AchillesFlurry.main_']
    out=[]
    for face in (1,-1):
        for presses,expected in [([],0),([3],1),([2,5,10,14,20],3),([12],0)]:
            c=Mips(image)
            o,p=0x81000000,0x81001000
            c.map(o,bytes(0x4000))
            c.write(o+0x84,p)
            c.write(p+8,scan.ids['ACHILLES'])
            c.write(p+0x44,face&0xffffffff)
            c.write(p+0x1b4,0x8000,2)
            c.write(p+0x1bc,0x8000,2)
            c.traps[0x800d94c4]=lambda cpu:None
            seq=[]
            def reset(cpu):
                assert cpu.r[4]==o and cpu.r[5]==0xdc
                assert cpu.r[6]==0 and cpu.r[7]==0x3f800000
                seq.append(tick)
            c.traps[0x800e6f24]=reset
            for tick in range(50):
                t=tick-(seq[-1] if seq else 0)
                # The intercepted SetStatus issues on_action_changed before
                # the first positive animation tick, also on DC -> DC.
                if tick==0 or (seq and t==1):
                    c.r[5]=0xdc if seq else 0xbf
                    c.write(p+0x24,c.r[5])
                    c.run(hook,a0=p)
                    assert c.read(p+0x9d4)==L['AchillesFlurry.main_'] and not c.read(p+0x188)
                if t>=17:break
                c.float_at(o+0x78,t)
                c.write(p+0x1be,0x8000 if tick in presses else 0,2)
                c.run(c.read(p+0x9d4),a0=o)
            assert len(seq)==expected and t==17,seq
            out.append([face,presses,seq,tick])
    return out


def check():
    audit.D=D
    scan=audit.Scan(D)
    previous=read(BASE/'r52/scan.json')
    assert previous['rom']==read(BASE/'candidate/qualification.json')['rom']
    results={'rom':scan.sha,'input':taps(scan),'windows':{}}
    def windows(data):
        ground=data[(data[:,5].astype(int)&2)!=0]
        return {f'{name}+{space}':[int(t) for t in sorted(set(ground[:,0]))
                                 if scan.gaps(ground[ground[:,0]==t],name,offset=space).min()<0]
                for name in ('MARIO','KIRBY','PUFF') for space in (0,80)}
    for name,actions in [('ACHILLES',[0xdc]),('SCORPION',[190,191]),('BLITZ',[192]),
                         ('GYARADOS',[190,191,193,194,195,196,197,199,201,*range(202,209)])]:
        scan.start(name)
        results[name]={}
        for a in actions:
            fid,cmd,flags=scan.route(a)
            events=scan.commands(cmd)
            v=scan.sample(fid,flags,events)
            gaps={n:round(float(scan.gaps(v,n).min()),2) for n in ('KIRBY','MARIO','PUFF')}
            ticks=sorted(set(int(i) for i in v[:,0]))
            print(name,hex(a),ticks,gaps,flush=True)
            if name=='GYARADOS':
                slot={190:'JAB_1',191:'JAB_2',199:'UTILT',201:'DTILT',207:'USMASH',208:'DSMASH'}.get(a,'FTILT' if a<202 else 'FSMASH')
                c,d=plan(slot)[2:]
                assert ticks==list(range(c,d))+(list(range(27,36)) if a==208 else [])
            if name in ('SCORPION','GYARADOS'):
                assert max(gaps.values())<0
                old=np.array(previous['moves'][name][audit.NAMES[a]]['volumes'])
                before,after=windows(old),windows(v)
                for target,values in after.items():
                    if target.endswith('+0'):
                        assert values,(name,a,target)
                        if name=='GYARADOS':
                            assert len(values)>len(before[target]) and values[0]<before[target][0]
                results['windows'][name+' '+audit.NAMES[a]]=dict(r52=before,r53=after)
            if name=='BLITZ':
                at=cmd+12
                for x in (at,at+20):
                    w=struct.unpack('>10H',scan.rom.block(x,20))
                    assert ((w[1]>>5)&255,w[6]>>6,((w[6]&63)<<4)|(w[7]>>12),w[9]>>7)==(19,38,101,42)
            results[name][hex(a)]=dict(ticks=ticks,closest=gaps)
    scan.start('KAMEK')
    glyph=scan.data(scan.rom.word(scan.addr+20))
    assert glyph==(E/'Kamek/glyph.bin').read_bytes()
    assert struct.unpack_from('>H',glyph,36)[0]==336
    attr=scan.rom.word(scan.addr+0x60)
    assert abs(struct.unpack_from('>f',scan.data(scan.rom.word(scan.addr)),attr)[0]-.92)<.0001
    from visual import presentation
    presentation()
    write(C/'combat.json',results)


if __name__=='__main__':
    b.lease()
    if sys.argv[1:]==['cpu']:
        from scripts.contact_r52 import cpu
        # The optional R52 CPU-only binary comparison is inapplicable here.
        # Still compare selector code and every patch byte with R51K.
        cpu.D,cpu.C,cpu.ORIGINAL=D,C,D/'cpu-only-parent'
        cpu.check()
    else:check()
