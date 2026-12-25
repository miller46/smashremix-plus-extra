"""Read resting opponent volumes from the scoped ROM, including alternate fighters."""
from body import *
from tests.test_css_preview_runtime import CssRom
from tests.css_native_files import compiled_file_table,compiled_fighter_count
from tests.blitz_mips import symbols
import tempfile
sys.path.insert(0,str(ROOT/'scripts/ssb64_model'))
import model_files as mf,figatree as ft,jointanim as ja

def roster(folder):
    rom=CssRom(next(folder.glob('*.z64')))
    assert sha(next(folder.glob('*.z64')))==read(folder/'build.json')['sha256']
    labels=symbols(folder/'logfile.log')
    tbl=compiled_file_table(rom)
    n=compiled_fighter_count(labels)
    names={v:k.split('.')[1].split('_character_struct')[0] for k,v in labels.items()
           if k.startswith('Character.') and k.endswith('_character_struct')}
    base_names='MARIO FOX DONKEY SAMUS LUIGI LINK YOSHI FALCON KIRBY PIKA PUFF NESS'.split()
    stock=base_names+['BOSS','METAL']+['N'+s for s in base_names]+['GDONKEY']
    out={}
    for i in range(n):
        if i in (12,27,28): continue # Master Hand, random select and none
        addr=struct.unpack_from('>I',rom.data,0x92610+i*4)[0]
        name=stock[i] if i<len(stock) else names[addr]
        try:
            me,ce=[tbl[rom.word(addr+x)] for x in (0,12)]
            main=bytes(me.extract('data'));char=bytes(ce.extract('data'))
            a=rom.word(addr+0x60)
            def val(k):return struct.unpack_from('>f',main,a+k)[0]
            sz=val(0)
            with tempfile.TemporaryDirectory(dir=OUT) as tmp:
                mp=Path(tmp)/'main';cp=Path(tmp)/'char'
                mp.write_bytes(main);cp.write_bytes(char)
                f=mf.load(mp,cp,me.tbl,me.res,ce.tbl)
            assert f.attr==a
            detail=f.details['hi'];joints=detail['joints']
            index=rom.word(0x80128DD8+10*20)>>22
            entry=rom.word(addr+0x64)+index*12
            motion=tbl[rom.word(entry)];flags=rom.word(entry+8)
            blob=bytes(motion.extract('data'))
            scripts,links=ft.pointer_array(blob,motion.tbl)
            order=ft.joint_order(f,flags)
            tracks={}
            for j,at in zip(order,scripts):
                if at and 4<=j<len(joints)+4:
                    tracks[j-4]=ft.play(blob,links,at,ja.rest_values(joints[j-4]),bool(flags&8),max_frames=28)['samples']
            assert len(tracks)>2
            snapshots=[]
            for tick in (0,13,26):
                world=[]
                for j in joints:
                    tr=tracks.get(j.index)
                    m=ja.matrix({k:x[min(tick,len(x)-1)] for k,x in tr.items()} if tr else ja.rest_values(j))
                    world.append(m if j.parent is None else world[j.parent]@m)
                boxes=[]
                for k in range(11):
                    joint,zone,grab,*box=struct.unpack_from('>iii6f',main,a+0x104+k*36)
                    if joint<4:continue
                    center=(world[joint-4]@np.r_[box[:3],1])[:3]*sz
                    # Each target is inside the native box. Ignore any extra radius
                    # an oversized target could gain from its personal scale.
                    radius=min(box[3:])*min(1,sz)*.5
                    if radius>0:boxes.append([*center.tolist(),float(radius)])
                assert boxes and np.isfinite(boxes).all()
                snapshots.append(boxes)
            item=dict(id=i,scale=sz,jostle=val(0x80),upper=val(0x9c),frames=snapshots)
            if name in ('GBOWSER','GYARADOS'):
                geom,_=mf.decode_model(f,joints,detail['mobjs'],[(j.index,j.dl) for j in joints if j.dl is not None])
                local=[(j,np.r_[v,1]) for tri in geom.tris for j,v,*_ in tri.corners]
                pts=np.array([(joints[j].world@v)[:3] for j,v in local])*sz
                item['bind_height']=float(np.ptp(pts[:,1]))
                item['idle_height']=float(np.ptp(np.array([(world[j]@v)[1] for j,v in local])*sz))
                if name=='GBOWSER':
                    # Only the posed contour is needed for the height comparison.
                    from PIL import Image,ImageDraw
                    canvas=Image.new('L',(512,512),0)
                    pen=ImageDraw.Draw(canvas)
                    for tri in geom.tris:
                        pts=[]
                        for j,v,*_ in tri.corners:
                            xyz=(world[j]@np.r_[v,1])[:3]*sz
                            pts.append((256+.147*xyz[2],384-.147*xyz[1]))
                        pen.polygon(pts,fill=255)
                    canvas.save(folder/'giga-mask.png')
                print(name,sz,item['bind_height'],item['idle_height'])
            out[name]=item
        except Exception as err:
            print('Unreadable',name,type(err).__name__,str(err)[:110])
    write(folder/'roster.json',out)
    print(len(out),'opponents of',n-3)
    assert len(out)==n-3
    return out
if __name__=='__main__':
    lease();roster(OUT/sys.argv[1])
