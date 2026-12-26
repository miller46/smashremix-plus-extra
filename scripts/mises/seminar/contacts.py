"""Decode the actual big-endian command tables, independent of the Python event writer."""
from review import *
from acting import STRIKES,AIRS

def windows(rom,address):
    result=[];tick=0;active=[]
    for _ in range(80):
        value=rom.word(address)
        if value==0:
            assert not active
            return result
        command=value>>26
        if command==1:tick+=value&65535
        elif command==6:
            if active:result.append(dict(first=first,stop=tick,boxes=active))
            active=[]
        elif command==3:
            if not active:first=tick
            assert first==tick
            r,x,y,z=struct.unpack('>Hhhh',rom.block(address+4,8))
            active.append(dict(joint=(value>>13)&255,center=[x,y,z],radius=r/2,damage=(value>>5)&255))
            address+=16
        elif command==38:address+=12
        else:assert command in (14,22),hex(value)
        address+=4
    raise ValueError('unterminated attack')

def verify_contacts(out,rom,labels):
    pkg=out/'Mises'
    model=mesh(pkg)
    v=np.array(model['v'])
    vertices=v[v[:,0]==6,1:]
    expected={k:([(on,off,d)]+([(21,26,d)] if k=='DSMASH' else [])) for k,(_,n,on,off,d,*_) in STRIKES.items()}
    expected.update(NSP_moveset=[(6,9,2),(14,18,4),(25,32,12)],USP_moveset=[(7,19,10)],
                    dsp_ground=[(15,22,16)],dsp_air=[(14,29,15)])
    checks={}
    for k,want in expected.items():
        name='MisesBook.'+k.lower() if k in STRIKES else 'MisesMovesData.'+k
        rows=windows(rom,labels[name])
        assert [(x['first'],x['stop'],x['boxes'][0]['damage']) for x in rows]==want,(k,rows)
        for x in rows:
            for b in x['boxes']:
                if b['joint']!=10:continue
                extent=float(np.linalg.norm(vertices-b['center'],axis=1).max())
                assert extent<=b['radius'],(k,b,extent)
                b['farthest_vertex']=extent
        checks[k]=rows
    write(out/'contacts.json',checks)
    print(len(checks),'decoded command scripts',sum(len(x) for x in checks.values()),'hit windows')

def suits(out,rom,labels,ident):
    from tests.css_native_files import NativePreviewFiles
    from smashremix_extra.image_appender import get_image_data,rgba5551,interleave
    from tests.css_native_files import compiled_file_table
    pkg=out/'Mises';model=read(pkg/'export-manifest.json')['model']
    atlas=bytes(compiled_file_table(rom)[0xA05].extract('data'))
    offset=rom.word(labels['CharacterSelect.portrait_offset_by_character_table']+4*ident)
    pix,w,h=get_image_data(pkg/'portrait.png')
    payload=rgba5551(pix)
    interleave(payload,h)
    assert atlas[offset-0x810:offset-0x10]==payload
    if 'suits' not in model:return
    profile=read(pkg/'profile.json')
    files=NativePreviewFiles(rom,labels);files.initialize()
    assert files.load(ident,0)
    cpu=files.cpu
    base=cpu.read(0x80116E10+ident*4)
    attrs=files.main(ident)+cpu.read(base+0x60)
    body=cpu.read(cpu.read(base+0x34))
    assert cpu.read(attrs+model['suit_attr'])==body+model['suit_header']
    offsets={j:0x8e8+4*profile['joints'][int(j)]['engine_id'] for j in model['suits']['Vienna']}
    actors=[0x80340000,0x80344000]
    expected={}
    for i,fp in enumerate(actors):
        cpu.write(fp+8,ident);cpu.write(fp+0x9c8,attrs)
        for n,offset in enumerate(offsets.values()):cpu.write(fp+offset,fp+0x1200+0x120*n)
    tests=[]
    for port,slot in [(0,0),(1,1),(0,3),(1,2),(0,99),(1,3),(0,2),(1,0)]:
        fp=actors[port]
        cpu.write(fp+16,slot,1)
        cpu.run(labels['MisesUniforms.update_'],a0=fp)
        expected[fp]=list(model['suits'].values())[slot if slot<4 else 0]
        for actor,displays in expected.items():
            for j,offset in offsets.items():
                p=cpu.read(cpu.read(actor+offset)+0x50)
                assert p==body+displays[j],(port,slot,j,hex(p),hex(body+displays[j]))
        tests.append([port,slot])
    write(out/'suits.json',dict(portrait=hex(offset),changes=tests,displays=len(offsets)))
    print('CSS portrait and 8 independent two-actor jacket changes')

def pair_view(out,case):
    """Use the real two-actor attachment fixture and the opponent's compiled capture clip."""
    from unittest.mock import patch
    from scripts.base_human import review as human_review
    with patch.dict(sys.modules,{'review':human_review}):
        from paired_view import together
    pkg=out/'Mises'
    actor=mesh(pkg)
    nv=len(actor['v'])
    partner=[(j+25,x,y,z) for j,x,y,z in actor['v']]
    from suits import SUITS
    colors=dict(zip(SUITS['Vienna'].split(),SUITS['Ivory'].split()))
    from suits import PARTS
    second=[[a+nv,b+nv,c+nv,colors.get(s,s) if actor['v'][a][0] in PARTS else s] for a,b,c,s in actor['f']]
    actor['v'].extend(partner)
    actor['f'].extend(second)
    w,h=192,202
    board=Image.new('RGB',(6*w,3*h),'#20374a')
    d=ImageDraw.Draw(board)
    req=[]
    for i,(slot,count) in enumerate([('GRAB_PULL',15),('THROW_F',17),('THROW_B',19)]):
        for t,m in enumerate(together(case,'Mises',case.size,slot,count)):actor['frames'][slot+str(t)]=m.round(5).tolist()
        for j in range(6):
            t=round(j*(count-1)/5)
            req.append(view(slot+str(t),-14,0,w,h,h-8,.148,-47))
            label(d,w*j+6,h*i+4,(slot+'   ' if not j else '')+str(t),12)
    for i,im in enumerate(render([actor],req,1)):board.paste(im,(i%6*w,i//6*h),im)
    board.save(out/'pair.png')
