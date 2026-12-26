"""Play the three Mises descent tracks with the compiled game's body loader and ticks."""
from stage import *
from review import read
from check_rom import symbols,CssRom,compiled_file_table
from tests.test_drmundo_air_runtime import FullAirRom
from scripts.drmundo.probe_air_native import Case
from scripts.drmundo.probe_air_world import body_actor,load_body,actual_body,O,FP,NODES,TRS
from scripts.blitz_humanoid.animation import unpack_pose,decode_tracks
import struct
import numpy as np

def run_falls(out):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    info=read(out/'build.json')
    path=out/info['rom']
    assert sha(path)==info['sha256']
    c=Case()
    c.package=out/'Mises'
    c.profile=read(c.package/'profile.json')
    c.labels=symbols(out/'logfile.log')
    c.rom=FullAirRom(path)
    c.own_id=int(info['id'],16)
    rom=CssRom(path)
    table=compiled_file_table(rom)
    base=c.labels['Character.MISES_character_struct']
    c.attrs=rom.word(base+0x60)
    c.main=bytes(table[rom.word(base)].extract('data'))
    c.size=struct.unpack_from('>f',c.main,c.attrs)[0]
    report={}
    for k,action in [('FALL',26),('FALL_AERIAL',27),('FALL_SPECIAL',58)]:
        index=rom.word(0x80128DD8+20*action)>>22
        row=rom.word(base+0x64)+index*12
        binary=bytes(table[rom.word(row)].extract('data'))
        assert binary==(c.package/'animations'/(k+'.bin')).read_bytes()
        flags=rom.word(row+8)
        desc=dict(hidden_roots=[],action=action,index=index,flags=flags)
        cpu=body_actor(c,desc,dict(native_flags=flags),binary,1)
        load_body(c,cpu)
        tracks=decode_tracks(binary,26)
        n=tracks[0].duration
        assert all(tr.loop and tr.duration==n for tr in tracks.values())
        sequence=[];maximum=0.
        for t in range(2*n+1):
            # load_body initializes frame zero. The match uses this per-frame entry.
            if t:cpu.run(0x800E07D4,a0=O,limit=300000)
            assert cpu.read(FP+0x24)==action
            delta=max(abs(cpu.float_at(NODES+i*0x100+off)-v) for i in range(25)
                      for off,v in zip(TRS,unpack_pose(tracks[i].sample(t%n))))
            maximum=max(maximum,delta)
            assert delta<.02,(k,t,delta,cpu.float_at(O+0x78))
            sequence.append(np.array(actual_body(c,cpu))[[6,8,12,19,24],:3,3])
        x=np.stack(sequence)
        assert np.max(abs(x[:n]-x[n:n*2]))<.025
        ranges=np.ptp(x,axis=0)
        assert np.max(ranges[2])>145 and np.max(ranges[3:])>100,(k,ranges)
        report[k]=dict(duration=n,native_samples=len(x),max_local_error=maximum,
                       spans=dict(zip(['book','head','finger','left_foot','right_foot'],ranges.round(2).tolist())))
        print(k,len(x),'native poses, largest channel error',maximum,flush=True)
    write(out/'native-falls.json',report)

if __name__=='__main__':run_falls(HOME/sys.argv[1])
