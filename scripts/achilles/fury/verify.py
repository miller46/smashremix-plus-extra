"""Run the native entrance, move interpreter and body player on the assembled A07 rows."""
from bind import *
import check,struct,re
from functools import lru_cache
sys.path.insert(0,str(ROOT/'tests'))
from scripts.scorpion.entrance_native_checks import NativeEntryChecks,ROLES,A
from scripts.blitz_humanoid.animation import decode_tracks
from tests.css_native_files import compiled_file_table
from tests.test_css_preview_runtime import CssRom
from blitz_mips import symbols

class Performance(NativeEntryChecks):
    def label(self,name,scope=''):
        assert name=='epochs'
        return 0x81760000

    def prepare(self,folder):
        rom=folder/'ssb64asm_extra.z64'
        receipt=read(folder/'build.json')
        self.sha=digest(rom)
        assert self.sha==receipt['sha256'] and receipt['inputs']==inventory(DEST)
        self.rom=A.MotionRom(rom)
        self.labels=symbols(folder/'symbols.log')
        self.struct=self.labels['Character.ACHILLES_character_struct']
        im=CssRom(rom)
        self.table=compiled_file_table(im)
        self.own_id=im.fighter_id(self.struct)
        self.profile=read(DEST/'profile.json')
        self.attrs=im.word(self.struct+0x60)
        self.main,self.motion,self.model=[bytes(self.table[im.word(self.struct+i)].extract('data')) for i in (0,4,12)]
        self.size=struct.unpack_from('>f',self.main,self.attrs)[0]
        self.files={k:int(f,16) for k,f in re.findall(r'constant ACHILLES_ANIM_(\w+)\(0x(\w+)\)',(folder/'File.asm').read_text())}
        self.begin=self.labels['AchillesIdentity.begin_']
        self.entry_bindings,self.entry_controls,self.entry_rows=[],[],[]
        self.expected_tracks={}
        for s in [*META,'IDLE']:
            tracks=decode_tracks((DEST/'animations'/(s+'.bin')).read_bytes(),26)
            self.expected_tracks[s]=[tracks[i+int(s in ENTRIES)] for i in range(25)]
        self.test_01_actual_four_entry_rows_two_Files_flags_events_and_native_callbacks()
        self.test_04_actual_compiled_begin_five_reciprocal_ownership_controls()
        for slot in ['IDLE','TAUNT',*MENU]:self.binding(slot)
        print('Native rows, actions, flags, commands, ownership controls OK',flush=True)

    @lru_cache(None)
    def binding(self,slot,action=None):
        # The entry fixture uses E0/E1 and E2/E3 separately.
        read=self.rom.word
        callbacks=[]
        if slot in MENU:
            # Drive the submotion body through the same joint loader in isolation.
            # The results overlay's choice and camera are outside this fixture.
            role=slot
            action=10
            index=MENU[slot]
            menu=read(self.struct+0x68)
            assert menu==self.labels['Character.ACHILLES_menu_array']
            assert index<read(read(self.struct+0x70))
            row=menu+12*index
            flags=1
        else:
            if slot in ROLES.values():
                action=next(a for a,r in ROLES.items() if r==slot)
                role=next(s for s,ids in ENTRIES.items() if action in ids)
                address=self.labels['Character.ACHILLES_action_array']+20*(action-0xdc)
                flags=FLAGS
            else:
                role=slot
                action={'TAUNT':0xbd,'IDLE':10}[role]
                address=0x80128dd8+20*action
                flags=0
            index=read(address)>>22
            callbacks=[read(address+4*i) for i in range(1,5)]
            row=read(self.struct+0x64)+12*index
            if role in ENTRIES:
                assert index==0xc7+action-0xe0
                assert callbacks==[0x8013df7c if action<0xe2 else 0x8013da94,0,0x8013db2c,0x800de348]
        f,cmd,actual=(read(row+j) for j in (0,4,8))
        label='quiet' if role=='IDLE' or role in MENU else role.lower()
        assert (f,cmd,actual)==(self.files[role],self.labels['AchillesIdentity.'+label],flags),(role,hex(f),hex(cmd),hex(actual))
        if label=='quiet':assert read(cmd)==0
        if role=='ENTRY_START':assert [read(cmd+j) for j in (0,4)]==[0x08000001,0x5c000001]
        binary=bytes(self.table[f].extract('data'))
        assert binary==(DEST/'animations'/(role+'.bin')).read_bytes()
        # The ordinary fixture expects an offset and adds MOTION on load.
        return dict(slot=slot,role=role,action=action,index=index,file=f,flags=flags,
              command=cmd if role in ENTRIES else cmd-A.MOTION,binary=binary,callbacks=callbacks)

    def fixture(self,facing=1):
        c=super().fixture(facing)
        self.current=c
        c.tick=0
        c.audio=[]
        c.visible=[]
        def sound(cpu):
            c.audio.append([c.tick,cpu.r[4]])
            cpu.r[2]=0
        c.traps[0x800269c0]=sound
        return c

    def advance(self,c):
        c.tick+=1
        super().advance(c)
        assert not any(c.read(A.FP+0x294+i*0xc4) for i in range(4))
        c.visible.append(not bool(c.read(A.FP+0x18e,1)&128))

    def entrance(self,facing):
        self.check_chain(facing)
        c=self.current
        print('Entry',facing,c.audio,c.graphics_requests,flush=True)
        assert c.audio==[[19,0x2b],[95,0x44]]
        assert [(e['clock'],e['effect'],e['joint']) for e in c.graphics_requests]==[(19,18,0),(25,18,0)]
        record=self.entry_rows[-1]
        assert record['rows'][0]['visibility_flags'][2]&128
        assert all(not (r['visibility_flags'][2]&128) for r in record['rows'][1:])
        record.update(sfx=c.audio,gfx=c.graphics_requests)
        return record

    def body(self,slot):
        c=self.fixture()
        self.load(c,slot)
        err=0
        for t in range(META[slot][0]+1):
            if t:self.advance(c)
            err=max(err,self.body_error(c,slot,t))
            assert err<.0001,(slot,t,err)
        print(slot,'max error',err,c.audio,c.graphics_requests,flush=True)
        if slot=='TAUNT':
            assert c.audio==[[12,RING],[22,RING],[38,0x43],[40,RING],[51,0x44]]
            assert [(e['clock'],e['effect'],e['joint']) for e in c.graphics_requests]==[(t,31,10) for t in KNOCKS]
        else:assert not c.audio and not c.graphics_requests
        return dict(max_trs_error=err,sfx=c.audio,gfx=c.graphics_requests,ticks=c.tick)
if __name__=='__main__':
    folder=OUT/sys.argv[1]
    p=Performance()
    p.prepare(folder)
    for route in (sys.argv[2:] or ['TAUNT','right','left',*MENU]):
        result=p.entrance(1 if route=='right' else -1) if route in ('left','right') else p.body(route)
        check.write(folder/(route+'.json'),dict(sha256=p.sha,live=False,result=result))
