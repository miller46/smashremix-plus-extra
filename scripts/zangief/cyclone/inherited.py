"""Review the inherited body with this mesh. Exclude any hidden root for stage travel."""
from review import *
sys.path.insert(0,str(ROOT/'scripts/ssb64_model'))
import figatree as ft
import jointanim as ja
def common(out):
    from audit import CssRom,compiled_file_table
    tab=compiled_file_table(CssRom(out/read(out/'build.json')['rom']))
    pkg=out/'Zangief'
    fighter=ft.MF.load(pkg/'main.bin',pkg/'character.bin',0x164)
    examples=[];shots=[];act=actor(pkg,[])
    for entry in read(out/'inherited.json'):
        k=entry['action']
        b=bytes(tab[int(entry['file'],16)].extract('data'))
        arr,ptrs=ft.pointer_array(b,ft.first_pointer_head(b))
        # Hidden nodes can be at either end. The shield direction is a
        # separate, stick-driven lookup, not the common status clock.
        if k=='Shield':continue
        order=ft.joint_order(fighter,int(entry['flags'],16))
        assert len(order)==len(arr),(k,order,len(arr))
        scripts=dict(zip(order,arr))
        played=[]
        for joint in PROFILE['joints'][:25]:
            ofs=scripts[joint['index']+4]
            rest=joint['bind_local']
            row=rest['rotation_radians']+rest['translation']+rest['scale']
            p=ft.play(b,ptrs,ofs,dict(zip(ja.EDITABLE,row)),max_frames=120) if ofs is not None else None
            played.append((p,row,joint['parent']))
        duration=max(p['frames'] for p,_,_ in played if p)
        frames_=[]
        for t in (0,int(duration*.38),int(duration*.73)):
            world=[]
            for p,row,parent in played:
                values=row
                if p:
                    values=[p['samples'][key][min(t,len(p['samples'][key])-1)] for key in ja.EDITABLE]
                m=matrix(values)
                world.append(m if parent is None else world[parent]@m)
            shots.append([0,k,len(frames_),-90]);examples.append((k,t))
            frames_.append(np.asarray(world)[:,:3,:])
        act['clips'][k]=dict(n=3,world=floats(frames_))
    pics=render([act],shots,170,164,.16)
    for p,(k,t) in zip(pics,examples):ImageDraw.Draw(p).text((4,3),k+' '+str(t),fill='#9abacf')
    board(out/'common.png',pics,6)
    print('Sampled inherited actions',len(examples)//3)
if __name__=='__main__':
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    out=D/sys.argv[1]
    common(out)
    if int(sys.argv[1][1:3])>=9:
        # Last check against the camera used for the inherited contact poses.
        kick=actor(out/'Zangief',['FAIR'])
        board(out/'kick.png',render([kick],[(0,'FAIR',14,a) for a in (-90,-54,-125,0)],
               548,360,.513),2)
