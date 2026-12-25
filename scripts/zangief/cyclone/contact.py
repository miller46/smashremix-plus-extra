"""Measure the compiled strike events against the packed moving body."""
from review import *
from strikes import STRIKES,AUTO
from tests.blitz_mips import CompiledRom,symbols
def measure(v):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    out=D/v;rom=CompiledRom(out/read(out/'build.json')['rom'])
    labels=symbols(out/'logfile.log')
    measurements={}
    for slot,phases in STRIKES.items():
        if not (out/'Zangief/animations'/(slot.upper()+'.bin')).exists():continue
        group='Dash' if slot=='dash_attack' else 'Combat' if slot in AUTO or slot.endswith('smash') else 'Attacks'
        pc=labels['Zangief.Zangief'+group+'Data.'+slot]
        hits=[];flags=[];clears=[];t=0
        for _ in range(56):
            op=rom.word(pc);kind=op>>26
            if op==0:break
            if kind==1:t+=op&0x3ffffff
            if kind==3:
                j=(op>>13)&127;r=(rom.word(pc+4)>>16)//2
                assert ((op>>20)&7)==0
                hits.append((t,j,r,(op>>5)&255,(rom.word(pc+12)>>22)&1023))
                pc+=16
            if kind==6:clears.append(t)
            if op>>24==0x58:flags.append((t,op&65535))
            pc+=4
        assert hits==[(a,j,r,dmg,deg) for a,b,js,r,dmg,deg,*_ in phases for j in js],(slot,hits)
        assert clears[-1]==phases[-1][1]
        if slot in AUTO:assert flags==[(0,0),(AUTO[slot][0],100),(AUTO[slot][1],0)],flags
        if slot=='jab_1':assert (12,1) in flags
        m=frames(out/'Zangief',slot.upper());vol=[]
        for a,b,js,r,*_ in phases:
            for tick in range(a,b):
                for j in js:
                    pos=m[tick,j-4,:,3]
                    vol.append((tick,j,*map(round,pos),r))
        lo=min(y-r for _,_,x,y,z,r in vol)
        front=max(z+r for _,_,x,y,z,r in vol);rear=min(z-r for _,_,x,y,z,r in vol)
        high=max(y+r for _,_,x,y,z,r in vol)
        print(slot,'z',rear,front,'y',lo,high)
        measurements[slot]=dict(events=hits,cancel=flags,clear=clears,volumes=vol)
    (out/'contacts.json').write_text(json.dumps(measurements))
if __name__=='__main__':measure(sys.argv[1])
