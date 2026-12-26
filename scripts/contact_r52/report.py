"""Tie review evidence, R51 controls, the native scenes and promotion to the same ROM."""
from pathlib import Path
import csv,hashlib,json,os,struct
from audit import D,ROOT,read,SIX,CssRom
from ghost import CLIPS

C=D/'candidate'
OLD=D.parent/'polish-r51/candidate'
HIST=D/'r51/candidate'
PROBES={
    'size':('jab1','Mario','Kirby'),
    'short':('jab1','Kirby','Kirby'),
    'open':('jab1','Kirby','Kirby'),
    'hold':('grab','Mario','Kirby'),
    'lift':('us','Kirby','Kirby'),
}
CONTROL={'jab1':('SubZero','Scorpion','Mario','Kirby',3,3),
         'jab2':('DrMundo','Skellington','Mario','Kirby',5,3),
         'up':('Boris','Boris','Kirby','Kirby',11,18)}


def tests():
    results=[]
    for folder,reference in [(HIST,OLD),(C,C)]:
        sha=read(reference/'build.json')['rom_sha256']
        for label,(a,b,t,u,p,q) in CONTROL.items():
            r=read(folder/f'scene-{label}.json')
            assert r['rom']==sha and r['passed']
            assert r['roster']==[a,0 if t=='Mario' else 8,b,8]
            for j,who,target,damage in [(0,a,t,p),(2,b,u,q)]:
                defender=[x[j+1] for x in r['ticks']]
                assert defender[-1]['percent']==damage
                results.append([who,('ut' if not j else 'us') if label=='up' else 'jab1',target,
                                str(damage)+'%',next(i+1 for i,x in enumerate(defender) if x['percent'])])
        for label,(move,t,u) in PROBES.items():
            path=folder/f'pair-{label}.json'
            record=read(path)
            assert record['rom']==sha
            assert record['fighters']==read(HIST/path.name)['fighters']
            for j,who,target in [(0,record['fighters'][0],t),(2,record['fighters'][1],u)]:
                assert record['start'][j+1]['kind']==(0 if target=='Mario' else 8)
                assert record['start'][j]['kind']==int(read(reference/'build.json')['packages'][who.upper()],16)
                def value(tick):
                    if move=='grab':
                        return 'catch' if tick[j]['catch'] and tick[j+1]['held'] else ''
                    pct=tick[j+1]['percent']
                    return str(pct)+'%' if pct else ''
                landed=next(((value(row),i+1) for i,row in enumerate(record['ticks']) if value(row)),('miss',None))
                assert record['connected'][j//2]==bool(landed[1])
                results.append([who,move,target,*landed])
    out=[]
    assert len(results)==32
    for a,b in zip(results[:16],results[16:]):
        assert a[:3]==b[:3]
        print(a[:3],a[3:],b[3:])
        out.append(dict(name=a[0],move=a[1],opponent=a[2],r51=a[3],r52=b[3],tick=b[4]))
    air=[read(folder/'air.json') for folder in (HIST,C)]
    assert air[0]['height']==86 and air[0]['distance']==320
    for record,reference in zip(air,(OLD,C)):
        info=read(reference/'build.json')
        assert record['rom']==info['rom_sha256']
        assert record['distance']==air[0]['distance'] and record['height']==air[0]['height']
        gengar=int(info['packages']['GENGAR'],16)
        assert [x['kind'] for x in record['start']]==[gengar,0,gengar,8]
        assert all(x['action']=='0xd2' for x in record['ticks'][0][::2])
        assert all(x['percent']==0 for x in record['start'])
    assert len(air[0]['ticks'])==16
    for old,new in zip(air[0]['ticks'],air[1]['ticks']):
        assert [(x['x'],x['y']) for x in old]==[(x['x'],x['y']) for x in new]
    for j,target in [(1,'Mario'),(3,'Kirby')]:
        def landed(r):
            return next(((str(t[j]['percent'])+'%',i+1) for i,t in enumerate(r['ticks'])
                         if t[j]['percent']),('miss',None))
        a,b=map(landed,air)
        assert a==('miss',None) and b==('16%',4)
        print('Gengar forward air',target,a,b)
        out.append(dict(name='Gengar',move='fa',opponent=target,r51=a[0],r52=b[0],tick=b[1]))
    return out


def tongue(before,after):
    a,b=[scan['moves']['GENGAR']['fa'] for scan in (before,after)]
    def slots(row):
        return [(t,r,mask,slot) for t,x,y,z,r,mask,slot in row['volumes']]
    assert slots(a)==slots(b)==[(t,r,3,slot) for t in range(5,13) for slot,r in enumerate((125,100))]
    path='moveset/FORWARD_AERIAL.bin'
    original=(D/'workspace/src/Mewtwo'/path).read_bytes()
    updated=(D/'workspace/extra_characters/Gengar'/path).read_bytes()
    assert original!=updated and len(original)==len(updated)
    assert (D/'Gengar-air.png').is_file()
    image=CssRom(C/'ssb64asm_extra.z64')
    at=image.offset(int(b['cmd'],16))
    assert image.data[at:at+len(updated)]==updated
    # Read Mewtwo's own command stream from the compiled action table as a control.
    mtwo=read(D/'Dragonite/roster.json')['MTWO']['id']
    # The fighter directory is at a raw ROM offset. Its entries are RAM addresses.
    address=struct.unpack_from('>I',image.data,0x92610+4*mtwo)[0]
    motion=image.word(0x80128dd8+20*0xd2)>>22
    ptr=image.word(image.word(address+0x64)+motion*12+4)
    at=image.offset(ptr)
    assert image.data[at:at+len(original)]==original


def index():
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1' and __debug__
    before,after=[read(D/version/'scan.json') for version in ('r51','r52')]
    assert before['redirects']==after['redirects']
    assert after['moves']['METAKNIGHT']['ft']['action']==after['redirects']['METAKNIGHT']['0xc3']
    assert after['redirects']['SNAKE']['0xcc']=='0x10f'
    old=read(OLD/'qualification.json')
    sha=read(C/'build.json')['rom_sha256']
    assert before['rom']==old['rom'] and after['rom']==sha
    cast=read(C/'sources.json')
    prior=read(OLD/'sources.json')
    diff={n:[k for k,v in cast[n].items() if v!=prior[n].get(k)] for n in cast if cast[n]!=prior[n]}
    assert set(diff)=={'Gengar','Core','Tall','Stout','Blitz','Mises','Zangief','Rodman'}
    assert set(diff['Gengar'])=={'animations/'+k+'.bin' for k in CLIPS}|{'main.asm','moveset/FORWARD_AERIAL.bin'}
    assert all(set(cast[n])==set(prior[n]) for n in cast)
    sheets=read(D/'motion-range.json')
    assert set(sheets)==set(CLIPS)
    assert sheets['HOVER_IDLE']['R52']['bob']>sheets['HOVER_IDLE']['R51']['bob']*5
    assert (D/'Gengar.html').exists() and (D/'strike-motion.json').exists()
    assert set(before['moves'])==set(after['moves'])=={n.upper() for n in cast}
    def rows(tag):
        with (D/tag/'contact.csv').open(newline='') as f:
            return {(r['fighter'],r['move']):r for r in csv.DictReader(f)}
    r51,r52=rows('r51'),rows('r52')
    assert r51.keys()==r52.keys()
    tongue(before,after)
    aerials=[r for r in r52.values() if r['test']=='direction']
    assert len(aerials)==175 and all(float(r[k])<=0 for r in aerials for k in ('MARIO','KIRBY'))
    ground=[key for key,r in r52.items() if r['no_overlap']!='']
    assert all(int(r52[key]['no_overlap'])<=int(r51[key]['no_overlap']) for key in ground)
    counts=[sum(int(records[key]['no_overlap']) for key in ground) for records in (r51,r52)]
    changes=[]
    catalog=[]
    for (n,k),row in r52.items():
        a,b=[r['moves'][n][k] for r in (before,after)]
        left,right=[v['volumes'] for v in (a,b)]
        assert {x[0] for x in left}=={x[0] for x in right},(n,k)
        changed=left!=right
        if changed:changes.append([n,k])
        if (n,k) in SIX:assert not changed
        catalog.append(dict(**row,changed=changed,prior=r51[n,k]))
    scenes=tests()
    result=dict(rom=sha,parent=old['rom'],actors=len(cast),actions=len(catalog),
                gaps=counts,ground=len(ground),aerials=len(aerials),
                changed=changes,files=diff,scenes=scenes,limits=after['excluded'])
    if (C/'follow-chain.json').is_file() and (C/'follow-grab.json').is_file():
        catch,chain=[read(C/('follow-'+key+'.json')) for key in ('grab','chain')]
        assert catch['rom']==chain['rom']==sha
        assert catch['fighters']==['Achilles','Mises'] and chain['fighters']==['DKUlt','DKUlt']
        result['spacing']=dict(catches=catch['linked'],second=chain['second'],damage=chain['damage'])
    (C/'contacts.json').write_text(json.dumps(result,indent=2))
    html=Path(__file__).with_name('results.html').read_text(encoding='utf8')
    page=html.replace('/*report*/',json.dumps(result)).replace('/*catalog*/',json.dumps(catalog))
    (D/'index.html').write_text(page,encoding='utf8')
    return result


def promote(result):
    review=index()
    assert result['rom']==review['rom']
    assert sum(s['r51']=='miss' for s in review['scenes'][:16])==9
    assert all(s['r52']!='miss' for s in review['scenes'])
    assert review['spacing']==dict(catches=[True,True],second=[True,True],damage=[[0,4,10],[0,4,10]])
    q=read(OLD/'qualification.json')
    assert q['passed'] and q['version']=='R51' and q['rom']==review['parent']
    assert result['gates']==q['gates'] and result['save_layout']==q['save_layout']
    assert result['bonus_order']==q['bonus_order'] and result['extras']==q['extras']
    assert hashlib.sha256((ROOT/'Playtest'/q['release']).read_bytes()).hexdigest()==q['rom']
    cpu=read(C/'cpu.json')
    assert cpu['rom']==result['rom'] and cpu['ids']==132 and cpu['capacity']==24
    assert cpu['max_ground']<=24 and cpu['max_air']<=24 and len(cpu['tests'])==7
    assert all(test['fixed'] and 'routine' in test for test in cpu['tests'])
    result.update(version='R52',parent=q['rom'],contacts=review['actions'],dream_land=len(review['scenes']),
                  spacing=review['spacing'],cpu_replays=len(cpu['tests']),cpu_capacity=cpu['capacity'])


if __name__=='__main__':
    # Refresh pre-replacement-table scans from the exact two ROMs.
    from audit import Scan
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1' and __debug__
    for key,folder in [('r51',OLD.parent),('r52',D)]:
        path=D/key/'scan.json'
        if not path.exists() or 'redirects' not in read(path):
            Scan(folder).run(path.parent)
    index()
