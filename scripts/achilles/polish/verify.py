"""A08 selection, announcer and results checks on a scoped compiled ROM."""
from presentation import *
from stage import OUT,DEST,WORK
import check,re,struct
from PIL import Image
from scripts.scorpion.probe_menu_native import Case,MenuRom,A
from scripts.blitz_humanoid.animation import decode_tracks,unpack_pose
from tests.test_css_preview_runtime import CssRom
from tests.css_native_files import compiled_file_table
from tests.blitz_mips import symbols
from smashremix_extra.audio import vadpcm
from smashremix_extra.image_appender import interleave,rgba5551,i8

folder=OUT/sys.argv[1]
path=folder/'ssb64asm_extra.z64'
receipt=check.read(folder/'build.json')
sha=receipt['sha256']
assert sha==check.digest(path) and check.inventory(DEST)==receipt['inputs']
rom=CssRom(path)
labels=symbols(folder/'symbols.log')
base=labels['Character.ACHILLES_character_struct']
own=rom.fighter_id(base)
assert own==int(receipt['id'],16)
table=compiled_file_table(rom)
build=WORK/'build/extra_characters/Achilles'
files={s:int(k,16) for s,k in re.findall(r'constant ACHILLES_ANIM_(\w+)\(0x(\w+)\)',(folder/'File.asm').read_text())}
roles={0:'IDLE',1:'WIN_1',2:'WIN_2',3:'WIN_3',4:'SELECTED',5:'LOSS',13:'SELECTED',14:'SELECTED'}

def announcer():
    def field(k):
        return rom.word(labels['Character.'+k+'.table']+own*4)
    fgm=struct.unpack('>H',rom.block(labels['CharacterSelect.fgm_table']+own*2,2))[0]
    assert fgm==field('winner_fgm') and fgm>0x500,(hex(fgm),hex(field('winner_fgm')))
    name=rom.block(field('str_winner_ptr'),9)
    assert name.upper()==b'ACHILLES\0',name
    def word(at):return struct.unpack_from('>I',rom.data,at)[0]
    # Follow both FGM tables to the relocated cartridge bank, including the
    # extended sequence table displacement (see Bomberman's R17 audit).
    fm,sm,ctl,raw=[word(k) for k in (0x3d798,0x3d790,0x3d750,0x3d754)]
    count=struct.unpack_from('>H',rom.data,word(0x3d768)+2)[0]
    delta=(((count+1)*8+15)&0xfff0)-0x35c0
    assert fgm<word(fm)
    block=rom.block(0x80076d50+delta+word(fm+4*(fgm+1)),17)
    assert block[:3]==bytes.fromhex('de00d1') and block[-1]==0xd0
    sfx=int.from_bytes(block[3:5],'big')&0x7fff
    art=rom.block(0x80073f80+delta+word(sm+4*(sfx+1)),13)
    assert art[0]==0x60 and art[3]==0x20 and art[7]==40,art.hex()
    sample=int.from_bytes(art[1:3],'big')&0x7fff
    bank=0x8004d9f0
    at=bank+word(ctl+0x28+4*sample)
    desc=bank+rom.word(at+8)
    offset,n,_,loop,book,_=struct.unpack('>6I',rom.block(desc,24))
    encoded=(DEST/'sounds/announcer.aifc').read_bytes()
    payload=rom.data[raw+offset:raw+offset+n]
    assert payload==encoded[256:] and not loop
    assert rom.block(bank+book+8,128)==encoded[0x70:0xf0]
    pcm,rate=vadpcm.decode_aifc(encoded[:256]+payload)
    assert len(pcm)==check.info['announcer']['samples'] and rate==16000 and max(map(abs,pcm))<32767
    vadpcm.write_wav(folder/'Achilleas.wav',pcm,rate)
    assert check.digest(folder/'Achilleas.wav')==check.digest(OUT/'Achilleas.wav')
    report=dict(sha256=sha,css_and_results=hex(fgm),name=name[:-1].decode(),rate=rate,
                duration=len(pcm)/rate,reverb=art[7],sample=sample,payload_bytes=n,live=False)
    print('Name call',report,flush=True)
    check.write(folder/'audio.json',report)

def artwork():
    portrait=rom.word(labels['CharacterSelect.portrait_offset_by_character_table']+4*own)
    assert portrait!=0x1078
    def pixels(fid,offset,name,encode):
        data=table[fid].extract('data')
        src=Image.open(DEST/(name+'.png')).convert('RGBA')
        b=bytearray(encode(list(src.getdata())))
        interleave(b,src.height)
        at=(struct.unpack_from('>I',data,offset-8)[0]&65535)*4
        assert data[at:at+len(b)]==b,(name,hex(offset),at)
    pixels(0xa05,portrait,'portrait',rgba5551)
    pixels(0xa05,portrait+0x860,'portrait_flash',rgba5551)
    logo=rom.word(labels['CharacterSelect.series_logo_offset_table']+4*own)
    pixels(0x14,logo,'series_logo',i8)
    # The appender extracts these PNGs from the repacked model at build time.
    actual=bytes(table[rom.word(base+12)].extract('data'))
    assert actual==(build/'character.bin').read_bytes()
    stock=Image.open(DEST/'stock_icon_0.png').convert('RGBA')
    for i in range(6):
        packed=Image.open(build/f'stock_icon_{i}.png').convert('RGBA')
        assert packed.size==stock.size and rgba5551(list(stock.getdata()))==rgba5551(list(packed.getdata()))
    hud=Image.open(DEST/'hud.png').convert('L')
    packed=Image.open(build/'hud.png').convert('RGBA').getchannel('A')
    assert packed.size==hud.size and np.max(abs(np.array(packed,dtype=int)-np.array(hud)))<=9
    print('Portrait, flash, winged spear and six stock icons verified',flush=True)
    check.write(folder/'icons.json',dict(sha256=sha,portrait=hex(portrait),logo=hex(logo),stock_icons=6))

class Menu(Case):
    def label(self,name,scope=''):
        assert name=='epochs'
        return 0x81760000
    def prepare(self):
        self.rom=MenuRom(path)
        self.struct,self.own_id,self.labels,self.table=base,own,labels,table
        self.profile=check.read(DEST/'profile.json')
        self.attrs=rom.word(base+0x60)
        self.main,self.motion,self.model=[bytes(table[rom.word(base+i)].extract('data')) for i in (0,4,12)]
        self.size=struct.unpack_from('>f',self.main,self.attrs)[0]
        assert rom.word(labels['CharacterSelect.selection_action_table']+own*4)==0x10004
        ptr=rom.word(base+0x68)
        assert rom.word(rom.word(base+0x70))==15
        self.menu_rows=[dict(file=rom.word(ptr+i*12),event=rom.word(ptr+i*12+4),flags=rom.word(ptr+i*12+8)) for i in range(15)]
        for i,role in roles.items():
            self.binding('MENU_'+str(i))
        print('Eight owned menu rows, selection 0x10004, no donor commands',flush=True)
    def binding(self,slot,action=None):
        index=int(slot[5:])
        role=roles[index]
        row=self.menu_rows[index]
        f,cmd,flags=row['file'],row['event'],row['flags']
        assert (f,cmd,flags)==(files[role],labels['AchillesIdentity.quiet'],1) and rom.word(cmd)==0
        binary=bytes(table[f].extract('data'))
        assert binary==(DEST/'animations'/(role+'.bin')).read_bytes()
        return dict(slot=slot,action=0x10000+index,index=index,file=f,command=cmd-A.MOTION,flags=flags,binary=binary,callbacks=[])
    def play(self,i):
        name=roles[i]
        tracks=decode_tracks((DEST/'animations'/(name+'.bin')).read_bytes(),26)
        n=tracks[0].duration
        loop=tracks[0].loop
        assert loop==(i in (0,5))
        c=self.fixture()
        c.r[5]=0x10000+i
        c.run(0x803905cc,a0=A.O,limit=250000)
        high=0
        end=n+5 if i in (0,4,5) else 1
        for k in range(end+1):
            if k:c.run(0x80390584,a0=A.O,limit=250000)
            t=k%n if loop else min(k,n)
            assert c.float_at(A.O+0x78)==(t if t<n else 0),(name,k,c.float_at(A.O+0x78))
            assert c.read(A.FP+0x24)==0x10000+i and c.read(A.FP+0x9d4)==0
            for j in range(25):
                sample=unpack_pose(tracks[j].sample(t))
                for off,x in zip(A.TRS,sample):
                    high=max(high,abs(c.float_at(A.NODES+j*0x100+off)-x))
            assert high<.0001,(name,k,high)
        assert not c.graphics_requests and not any(v['kind']=='sound_IO' for v in c.menu_services)
        check.write(folder/f'menu-{i}.json',dict(sha256=sha,slot=i,role=name,ticks=n,checked=end,loop=loop,error=high,live=False))
        print(name,end,high,flush=True)

if __name__=='__main__':
    checks=sys.argv[2:] or ['audio','icons','4','5','0','1','2','3']
    if 'audio' in checks:announcer()
    if 'icons' in checks:artwork()
    player=Menu()
    player.prepare()
    for k in checks:
        if k.isdigit():player.play(int(k))
