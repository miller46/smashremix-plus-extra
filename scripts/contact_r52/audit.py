"""Inspect the compiled motion commands, joint poses and resting opponents for all 35 extras."""
from pathlib import Path
from functools import lru_cache
import csv, hashlib, json, os, struct, sys, tempfile
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT/'tests'), str(ROOT/'scripts/ssb64_model')]
from tests.test_css_preview_runtime import CssRom
from tests.css_native_files import compiled_file_table
from tests.blitz_mips import symbols
import model_files as mf, figatree as ft, jointanim as ja

D = ROOT/'artifacts/contact-r52-cpu'
NAMES = dict(zip(range(0xbe,0xd6),
    'jab1 jab2 dash ftH ftMH ft ftML ftL utF ut utB dt fsH fsMH fs fsML fsL us ds na fa ba ua da'.split()))
NAMES.update({0x4f:'riseF',0x50:'riseB',0x5d:'ledgeQ',0x5f:'ledgeS',0xa6:'grab'})
TARGETS = ['KIRBY','PUFF','MARIO','FALCON','DONKEY']
SIX = [('BORIS','ut'),('BORIS','us'),('SUBZERO','jab1'),('SCORPION','jab1'),
       ('DRMUNDO','jab1'),('SKELLINGTON','jab1')]


def read(p):
    return json.loads(p.read_bytes())


class Scan:
    def __init__(self, folder):
        info = read(folder/'candidate/build.json')
        self.rom = CssRom(folder/'candidate/ssb64asm_extra.z64')
        self.sha = hashlib.sha256(self.rom.data).hexdigest()
        self.labels = symbols(folder/'candidate/symbols.log')
        assert self.sha == info['rom_sha256'] == read(folder/'Dragonite/build.json')['sha256']
        self.table = compiled_file_table(self.rom)
        self.roster = read(folder/'Dragonite/roster.json')
        assert len(self.roster)==129
        self.ids = {k.upper():int(info['packages'][k.upper()],16)
                    for k in read(folder/'candidate/sources.json')}
        assert len(self.ids)==35

    @lru_cache(maxsize=32)
    def data(self, fid):
        return bytes(self.table[fid].extract('data'))

    def start(self, name):
        self.name = name
        self.addr = struct.unpack_from('>I',self.rom.data,0x92610+4*self.ids[name])[0]
        assert self.roster[name]['id']==self.ids[name]
        self.extra = self.labels['Character.'+name+'_action_array']
        end = self.labels['Character.'+name+'_menu_array']
        self.count = (end-self.extra)//20
        assert 0 < self.count < 150
        a,b = (self.rom.word(self.addr+i) for i in (0,12))
        with tempfile.TemporaryDirectory(dir=D) as tmp:
            mp,cp = Path(tmp)/'m',Path(tmp)/'c'
            mp.write_bytes(self.data(a))
            cp.write_bytes(self.data(b))
            self.model = mf.load(mp,cp,self.table[a].tbl,self.table[a].res,self.table[b].tbl)
        self.joints = self.model.details['hi']['joints']
        self.scale = self.roster[name]['scale']

    def route(self,a):
        word = self.rom.word
        motion = word(0x80128dd8+20*a if a<0xdc else self.extra+20*(a-0xdc))>>22
        entry = word(self.addr+0x64)+motion*12
        if motion==1023 or entry+12>self.extra:
            return 0,0,0
        return tuple(word(entry+i) for i in (0,4,8))

    def replacements(self,n):
        """Read the substitutions used by ftMainSetStatus, before naming attacks."""
        table=self.labels['Character.action_replace_map.table']
        ptr=self.rom.word(table+4*self.ids[n])
        result={}
        if not ptr:return result
        for i in range(128):
            a,b=divmod(self.rom.word(ptr+4*i),65536)
            if a==0xffff:return result
            assert a not in result
            result[a]=b
        raise ValueError('unterminated action replacement table for '+n)

    def commands(self,at):
        # Earlier local motions can reference the fighter's original command bank.
        def resolve(p):
            if 0x80400000<=p<0x80800000:
                return self.rom.data,self.rom.offset(p)
            data = self.data(self.rom.word(self.addr+4))
            if p>0xffff and (p&65535)*4<len(data):
                # Relocatable bank pointers carry the next link in the high half.
                p=(p&65535)*4
            if not 0<p<len(data): raise ValueError(f'bank {p:#x}')
            return data,p
        self.partial=None
        data,i = resolve(at)
        t,active,out,loops,calls = 0,{ },[],[],[]
        for _ in range(512):
            w, = struct.unpack_from('>I',data,i)
            op,slot = w>>26,(w>>23)&7
            i+=4
            if w>>24==0xdb:
                data,i=resolve(w&65535)
                continue
            if w>>24 in (0xd6,0xd9,0xdc):
                i+=4
                continue
            if 0xd0<=w>>24<=0xde:continue
            if op==0: break
            if op in (1,2):
                end = (t if op==1 else 0)+(w&0xffff)
                if end>300: raise ValueError('long script')
                if active:
                    out.extend((u,tuple(active.values())) for u in range(t,end))
                t = max(t,end)
            elif op==3:
                j = ((w>>13)&127)-4
                size,x,y,z,kb = struct.unpack_from('>HhhhI',data,i)
                if kb&3: active[slot]=(j,[x,y,z,1],size/2,kb&3,slot)
                else: active.pop(slot,None)
                i+=16
            elif op==4:
                if slot in active:
                    x,y,z=struct.unpack_from('>hhh',data,i-2)
                    active[slot]=(active[slot][0],[x,y,z,1],*active[slot][2:])
                i+=4
            elif op==5: active.pop(slot,None)
            elif op==6: active.clear()
            elif op in (12,46): i+=4
            elif op in (38,39): i+=12
            elif op==32: loops.append([w&65535,i])
            elif op==33:
                if not loops:raise ValueError('loop end without a local start')
                loops[-1][0]-=1
                if loops[-1][0]>0: i=loops[-1][1]
                else: loops.pop()
            elif op in (34,36):
                if op==34: calls.append((data,i+4))
                if op==36 and out and not active: break
                data,i = resolve(struct.unpack_from('>I',data,i)[0])
            elif op==35:
                if not calls: break
                data,i = calls.pop()
            elif op not in (7,8,9,10,11,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,37,39,40,41,42,43,44,45,47,48,49,50,51):
                if out and not active: break
                raise ValueError('opcode '+str(op))
        else: raise ValueError('unbounded script')
        if active:
            # Beyond the last explicit wait only the action's runtime exit
            # determines the end. Keep the known ticks and flag the open tail.
            self.partial='active at script exit'
            if not out: raise ValueError(self.partial)
        return out

    def frames(self,fid,flags,length):
        d = self.data(fid)
        arr,links = ft.pointer_array(d,self.table[fid].tbl)
        order = ft.joint_order(self.model,flags)
        tracks = {}
        for j,p in zip(order,arr):
            if p and 4<=j<len(self.joints)+4:
                tracks[j-4] = ft.play(d,links,p,ja.rest_values(self.joints[j-4]),
                                      bool(flags&8),max_frames=length)['samples']
        def pose(t):
            w=[]
            for j in self.joints:
                tr=tracks.get(j.index)
                mat=ja.matrix({k:x[min(t,len(x)-1)] for k,x in tr.items()} if tr else ja.rest_values(j))
                w.append(mat if j.parent is None else w[j.parent]@mat)
            return w
        return pose

    def sample(self,fid,flags,events):
        pose=self.frames(fid,flags,events[-1][0]+1)
        out=[]
        for t,hits in events:
            w=pose(t)
            for j,v,r,mask,slot in hits:
                if j!=-4 and not 0<=j<len(w):raise ValueError('bone '+str(j+4))
                p=(np.array(v) if j==-4 else w[j]@v)[:3]*self.scale
                out.append([t,*p,r,mask,slot])
        assert np.isfinite(out).all()
        return np.array(out)

    def gaps(self,v,other,side=1,offset=0):
        victim=self.roster[other]
        b=np.array(victim['frames'])
        dz=victim['jostle']+self.roster[self.name]['jostle']+offset
        p=b[:,:,None,:3]*[-side,1,-side]+[0,0,dz*side]
        return (np.linalg.norm(v[None,None,:,1:4]-p,axis=-1)-b[:,:,None,3]-v[:,4]).min(axis=(1,2))

    def aerial(self,v,k,other):
        b=np.array(self.roster[other]['frames'])
        side=-1 if k=='ba' else 1
        lo,hi = {'ua':([0,160,0],[0,800,240]),'da':([0,-500,0],[0,0,240])}.get(k,([0,-160,210],[0,320,370]))
        p=v[None,None,:,1:4]*[side,1,side]+b[:,:,None,:3]*[1,-1,1]
        return (np.linalg.norm(p-np.clip(p,lo,hi),axis=-1)-b[:,:,None,3]-v[:,4]).min()

    def run(self,out):
        out.mkdir(exist_ok=True)
        rows,raw,excluded,six,maps=[],{},{},{},{}
        for n in self.ids:
            self.start(n)
            raw[n]={}
            excluded[n]={}
            redirects=self.replacements(n)
            maps[n]={hex(a):hex(b) for a,b in redirects.items()}
            names={b:NAMES[a] for a,b in redirects.items() if a in NAMES}
            if n=='METAKNIGHT':
                # JAB_START switches to JAB_LOOP, where the first swipe lives.
                assert redirects[0xbe]==0xec
                names[0xed]='jab1'
                names[0xec]='jabStart'
            for a in [*NAMES,*range(0xdc,0xdc+self.count)]:
                k='base '+hex(a) if a in redirects else names.get(a,NAMES.get(a,hex(a)))
                fid,cmd,flags=self.route(a)
                if not fid or not cmd or cmd==0x80000000:continue
                if n=='SNAKE' and cmd==self.labels['Snake.moveset_tiltF2']:k='ft2'
                try:
                    events=self.commands(cmd)
                    if not events:continue
                    v=self.sample(fid,flags,events)
                except (ValueError,IndexError,KeyError,RuntimeError,struct.error) as ex:
                    excluded[n][k]=str(ex)
                    continue
                assert k not in raw[n],(n,k,a)
                raw[n][k]=dict(action=hex(a),fid=fid,cmd=hex(cmd),flags=flags,volumes=v.round(3).tolist())
                if self.partial:excluded[n][k]=self.partial
                ground=v[(v[:,5].astype(int)&2)!=0]
                air=k in ('na','fa','ba','ua','da')
                row=dict(fighter=n,move=k,action=hex(a),first=int(v[0,0]),last=int(v[-1,0]),
                         samples=len(v),tail=self.partial or '',test='direction' if air else 'standing' if len(ground) else 'air only')
                for other in TARGETS:
                    if air: row[other]=round(float(self.aerial(v,k,other)),1)
                    elif len(ground): row[other]=round(float(self.gaps(ground,other).min()),1)
                if len(ground) and k in ('jab1','jab2','ft','dt','ut','fs','us','ds','dash','grab'):
                    results={other:self.gaps(ground,other).round(2).tolist() for other in self.roster}
                    row['no_overlap']=sum(min(g)>0 for g in results.values())
                    if (n,k) in SIX:six[n+' '+k]=results
                    if k=='ds':row['rear_Kirby']=round(float(self.gaps(ground,'KIRBY',-1).min()),1)
                    for other in ('MARIO','KIRBY'):
                        row['step_'+other]=round(float(self.gaps(ground,other,1,80).min()),1)
                rows.append(row)
            print(n,len(raw[n]),'gaps',[(r['move'],r.get('KIRBY'),r.get('MARIO')) for r in rows
                  if r['fighter']==n and r['move'] in NAMES.values() and max(r.get('KIRBY',0),r.get('MARIO',0))>0],flush=True)
        (out/'scan.json').write_text(json.dumps(dict(rom=self.sha,moves=raw,excluded=excluded,six=six,redirects=maps)))
        with (out/'contact.csv').open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
            writer.writeheader()
            writer.writerows(rows)
        print(len(rows),'contacts',sum(map(len,excluded.values())),'unresolved')
        assert len(six)==6 and all(max(g[t])<0 for g in six.values() for t in ('KIRBY','MARIO'))
        basic=set('jab1 dash ft ut dt fs us ds na fa ba ua da grab'.split())
        for n,moves in raw.items():
            # Snake's forward smash dispatches Nikita. No inline body hit.
            missing=basic-moves.keys()
            assert missing==({'fs'} if n=='SNAKE' else set()),(n,missing)


if __name__=='__main__':
    assert __debug__ and os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    prev=sys.argv[1]=='r51'
    Scan(ROOT/'artifacts/polish-r51' if prev else D).run(D/('r51' if prev else 'r52'))
