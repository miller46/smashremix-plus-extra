"""Check the installed court kit and both sides of each timed callback."""
import struct
from tests.blitz_mips import Mips
from scripts.rodman.foundation import audit as A
from smashremix_extra.image_appender import get_image_data,ia8,interleave
from .timing import JABS,KIT

def check(out,r,labels,ident,table):
    atlas=bytes(table[0x11].extract('data'))
    addr=labels['CharacterSelect.name_texture_table']
    ref=r.word(addr+ident*4)
    pixels,w,h=get_image_data(out/'Rodman/nameplate.png')
    data=ia8(pixels)
    interleave(data,h)
    assert (w,h)==(72,16) and atlas[ref-16-len(data):ref-16]==data,(ref,atlas.find(data))
    # Compare decoded IA8 at both 1x and 4x against the other name slots.
    from PIL import Image,ImageDraw
    panel=Image.new('RGB',(470,400),'#192434')
    pen=ImageDraw.Draw(panel)
    for i,slot in enumerate([0,3,7,8,ident]):
        end=r.word(addr+slot*4)-16
        visible,stride,offset,rows=struct.unpack_from('>HH6xHH',atlas,end)
        assert offset*4+stride*rows==end and visible<=stride
        packed=bytearray(atlas[offset*4:end])
        interleave(packed,rows)
        plate=Image.new('RGBA',(stride,rows))
        plate.putdata([(17*(x>>4),)*3+((x&15)*17,) for x in packed])
        pen.text((12,i*80+34),f'{slot:02X}',fill='#d0eb72')
        for x,z in [(54,1),(154,4)]:
            large=plate.crop((0,0,visible,rows)).resize((visible*z,rows*z),Image.Resampling.NEAREST)
            panel.paste(large,(x,80*i+40-z*8),large)
    panel.save(out/'names.png')
    info=A.read(out/'Rodman/court.json')
    events={}
    for k,(duration,marks) in KIT.items():
        p=labels['RodmanKitData.'+k.lower()]
        tick=0
        hits=[];clear=[];flags=[];sound=[];shake=[]
        for i in range(40):
            word=r.word(p)
            p+=4
            code=word>>26
            if not word:break
            if code==1:tick+=word&65535
            elif code==3:
                fields=struct.unpack('>HHhhhHHHHH',r.block(p-4,20))
                hits.append((tick,word>>13&63,word>>5&255,fields[6]>>6))
                p+=16
            elif word==0x18000000:clear.append(tick)
            elif code==14:sound.append((tick,word&65535))
            elif code==22:flags.append((tick,word&65535))
            elif word==0x98008000:
                assert r.block(p,12)==bytes(12)
                shake.append(tick)
                p+=12
            else:raise ValueError((k,hex(word)))
        assert not word and tick==duration and flags==[(0,0),(duration,1)]
        assert clear==[0,marks['HIT_OFF']],(k,clear)
        if k in JABS:
            n,a,b,damage,targets=JABS[k]
            expected=[(a,j[0],damage,39 if damage==6 else 69) for j in targets]
        else:
            air=k.endswith('AIR')
            expected=[(13,j,13,270 if air else 68) for j in (16,15)]+[(16,4,13,68)]
            if not air:expected.append((16,4,13,108))
            assert shake==[16] and [x for x,v in sound]==[9,16]
        assert hits==expected,(k,hits)
        events[k]=dict(hits=hits,clears=clear,sounds=sound,shake=shake)
    obj=0x81000000
    fp=obj+0x800
    def player(status,t,air):
        c=Mips(r)
        c.map(obj,bytes(0x4000))
        for loc,val in [(obj+0x84,fp),(fp+4,obj),(fp+8,ident),(fp+0x24,status),
                         (fp+0x14c,air),(fp+0x148,0x02a55ad3)]:
            c.write(loc,val)
        c.float_at(obj+0x78,t)
        return c
    cases=0
    for status,air in [(0xe9,1),(0xe6,0),(0xe9,0),(0xe6,1),(0xbe,1)]:
        for t in (0,9,9.5,10,16,19,19.75,20,34):
            c=player(status,t,air)
            c.float_at(fp+0x4c,-10)
            c.traps[labels['RodmanBasketball.physics_']]=lambda c:None
            c.run(labels['RodmanKit.box_physics_'],a0=obj)
            dive=status==0xe9 and air and 10<=t<20
            assert c.float_at(fp+0x4c)==(-72 if dive else -10),(status,air,t)
            assert c.read(fp+0x148)==0x02a55ad3 and c.read(fp+0x14c)==air
            cases+=1
    for status,start,end in [(0xbe,8,13),(0xbf,9,14)]:
        for t in range(17):
            for fresh,air in [(0,0),(0x8000,0),(0x4000,0),(0x8000,1)]:
                c=player(status,t,air)
                c.write(fp+0x1b4,0x8000,2)
                c.write(fp+0x1be,fresh,2)
                c.traps[0x80149e24]=lambda c:c.r.__setitem__(2,0)
                c.run(labels['RodmanKit.queue_interrupt_'],a0=obj)
                assert c.read(fp+0x17c)==(fresh==0x8000 and not air and start<=t<=end)
                cases+=1
    A.write(out/'floor.json',dict(ref=hex(ref),grip=info['grip'],events=events,callbacks=cases))
    print('Packed name, five action scripts,',cases,'callback cases',flush=True)
