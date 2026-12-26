"""Check motion commands, linked announcer and per-player display installs in the ROM."""
import json,re,struct
from tests.blitz_mips import Mips
from .timing import HITS,LAND
from scripts.blitz_humanoid.profile import target,chain

def inspect(out,r,labels,ident):
    def u16(addr):return int.from_bytes(r.block(addr,2),'big')
    entries={}
    sounds=set()
    for k,events in HITS.items():
        addr,=[v for name,v in labels.items() if name.endswith('Data.'+k.lower()) and 'Rodman' in name]
        tick=0
        contacts=[]
        clear=[]
        autocancel=[]
        for _ in range(50):
            word=r.word(addr)
            addr+=4
            code=word>>26
            if not word:break
            if code==1:tick+=word&65535
            elif code==3:
                fields=struct.unpack('>10H',r.block(addr-4,20))
                bone=(word>>13)&0x3f
                contacts.append((tick,bone,word>>5&255,fields[6]>>6))
                addr+=16
            elif word==0x18000000:clear.append(tick)
            elif code==14:sounds.add(word&65535)
            elif code==22:autocancel.append((tick,word&65535))
            else:raise ValueError((k,hex(word)))
        assert contacts==[(h.start,b,h.damage,h.angle) for h in events for b in h.joints],(k,contacts)
        assert clear==[0]+[h.stop for h in events]
        assert autocancel==([(0,0),(3,100),(LAND[k][0],0)] if k in LAND else [])
        entries[k]=dict(contacts=contacts,clear=clear,cancel=autocancel)
    css=u16(labels['CharacterSelect.fgm_table']+ident*2)
    win=r.word(labels['Character.winner_fgm.table']+ident*4)
    assert css==win and css not in (0,0x2b7)
    bank=dict(re.findall(r'constant (ANNOUNCER|BOUNCE|SQUEAK)\((0x[\dA-Fa-f]+)\)',(out/'installed.asm').read_text()))
    ids=[int(bank[k],16) for k in ['ANNOUNCER','BOUNCE','SQUEAK']]
    assert ids[0]==css and set(ids[1:])<=sounds
    copies={}
    pkg=out/'Rodman'
    for path in (pkg/'sounds').glob('*.aifc'):
        sample=path.read_bytes()
        assert sample[240:244]==b'SSND'
        length=int.from_bytes(sample[244:248],'big')-8
        at=r.data.find(sample[256:256+length])
        assert at>0
        copies[path.stem]=[at,length]
    heads=json.loads((out/'heads.json').read_bytes())
    cpu=Mips(r)
    pointers={}
    hook=labels['RodmanHair.update_']
    for port in (0,1):
        who=0x81000000+port*0x10000
        cpu.map(who,bytes(0x2000))
        cpu.write(who+8,ident)
        cpu.write(who+0x914,who+0x1000)
        cpu.write(who+0x918,who+0x1200)
        bank=0x80201000+0x40000*port
        cpu.write(who+0x1050,bank+103664)
        cpu.write(who+0x1250,bank+heads[0])
        pointers[who]=bank+heads[0]
    for color in (1,0,3,2,4,5,0xff):
        for port,who in enumerate(pointers):
            choice=(color+3)%6 if port else color
            cpu.write(who+0x10,choice,1)
            cpu.run(hook,a0=who)
            pointers[who]=0x80201000+0x40000*port+heads[choice if choice<6 else 0]
            assert all(cpu.read(q+0x1250)==v for q,v in pointers.items())
    cpu.write(who+8,ident+1)
    cpu.write(who+0x10,2,1)
    cpu.run(hook,a0=who)
    assert cpu.read(who+0x1250)==pointers[who]
    model=(out/'processed/character.bin').read_bytes()
    main=(out/'processed/main.bin').read_bytes()
    offset=r.word(labels['Character.RODMAN_character_struct']+0x60)
    field=target(main,offset+0x340)
    pal=target(main,field+4)
    palettes=[model[target(model,pal+4*i):target(model,pal+4*i)+32] for i in range(6)]
    assert len(set(palettes))==6
    links=set(chain(model,4))
    for head in heads:
        assert head+116 in links and model[head+2104]==0xdf
    result=dict(commands=entries,announcer=css,sound_ids=ids,samples=copies,head_offsets=heads,
                switches=14,stock_palettes=len(set(palettes)))
    (out/'court-tests.json').write_text(json.dumps(result,indent=2))
    print('Commands, sound, both ports, six stock palettes confirmed')
