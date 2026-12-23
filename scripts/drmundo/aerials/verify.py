"""Verify flight and landing action bindings, hit definitions and autocancel clocks in the ROM."""
from scripts.drmundo.aerials.ward import SLOTS,AERIALS,COMBAT,markers,read,save,digest
from scripts.blitz_humanoid.animation import decode_tracks
import re

def verify_air(folder,pkg,image,labels,files,kind,built):
    meta=read(pkg/'source-manifest.json')
    sound={k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',(built/'main.asm').read_text())}
    names=('CLEAVER','GLOVE','HEW','CLANK','BELLY','BOOTS')
    assert len({sound[k] for k in names})==len(names)
    # The fighter hand dispatcher chains to the grab hook. A hold exits
    # through a separate callback from the one that chooses a throw.
    base='DrMundoGrabs.on_action_changed_.'
    stores=[image.word(pc) for pc in range(labels[base+'_wait'],labels[base+'_throw'],4)]
    assert stores.count(0xac8809dc)==1 and 0xac8809d8 not in stores
    info=meta['aerials']['actions']
    assert set(SLOTS)==set(info)
    checks={}
    for s,a in SLOTS.items():
        m=markers(s)
        assert m==dict(meta['animations'][s]['markers'])==info[s]['markers']
        cid=files['DRMUNDO_ANIM_'+s]
        path=pkg/'animations'/(s+'.bin')
        assert meta['animations'][s]['sha256']==digest(path)
        assert all(r.duration==m['END'] and not r.loop for r in decode_tracks(path.read_bytes(),26).values())
        row=0x80128dd8+20*a
        address=labels['Character.DRMUNDO_param_array']+12*(image.word(row)>>22)
        pc=labels['DrMundoCombatData.'+s.lower()]
        assert [image.word(address+i) for i in (0,4,8)]==[cid,pc,1]
        hits=[];ends=[];cues=[];lag=[]
        tick=0
        for _ in range(36):
            w=image.word(pc)
            op=w>>26
            pc+=4
            if not w:break
            if op==1:tick+=w&0x3ffffff
            elif op==2:tick=w&0x3ffffff
            elif op==3:
                def signed(x):return ((x+32768)&65535)-32768
                v,b,k,z=[image.word(pc+i) for i in (0,4,8,12)]
                pc+=16
                assert (w&15)==0 and (w>>20&7)==0
                hits.append(dict(t=tick,joint=w>>13&127,damage=w>>5&255,angle=k>>22&1023,
                    center=[signed(v),signed(b>>16),signed(b)],radius=v>>17,id=w>>23&7,sound=z>>17&15))
            elif op==6:ends.append(tick)
            elif op==22:lag.append([tick,w&255])
            elif op==14:cues.append([tick,'sound',w&65535])
            elif op==38:
                cues.append([tick,'effect',w>>10&255,w>>19&127])
                pc+=12
            else:raise AssertionError((s,tick,hex(w)))
        else:raise AssertionError('unterminated '+s)
        if s in AERIALS:
            r=COMBAT[s]
            assert ends==[0,m['HIT_OFF']]
            assert lag==[[0,0],[m['AUTO_CANCEL_OFF'],100],[m['AUTO_CANCEL_ON'],0]]
            assert len(hits)==(2 if s=='NAIR' else 1)
            for i,h in enumerate(hits):
                expected=(10,[70,-16,-11],99) if s=='BAIR' else (6,[48,22,7],293) if i else (16,[-2,-148,-56],276)
                assert (h['joint'],h['center'],h['radius'])==expected
                assert h['id']==i and h['t']==m['HIT_ON'] and h['angle']==r['angle']
                assert h['damage']==r['body_damage' if i else 'damage']
        else:
            assert ends==[0] and not lag and not hits
        assert [[int(t),sound[cmd.split('.')[-1][:-1]]] for t,cmds in info[s]['cues'].items()
            for cmd in cmds if '.SFX(' in cmd]==[[t,num] for t,key,num,*_ in cues if key=='sound']
        checks[s]=dict(action=a,file=cid,hits=hits,cues=cues,marks=m,flags=1,lag=lag,
            callbacks=[image.word(row+i) for i in [4,8,12,16]],clears=ends)
    assert len(set(r['file'] for r in checks.values()))==10
    save(folder/'air.json',dict(sha256=digest(folder/'ssb64asm_extra.z64'),actions=checks,
        sounds={k:sound[k] for k in names}))
    print('All ten aerial and landing files, hit windows, damage and autocancel flags verified.')
