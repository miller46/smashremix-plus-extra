"""Read the actual size, camera and collision fields at their native offsets."""
from check import *
lease()
folder=OUT/sys.argv[1]
rom=next(folder.glob('*.z64'))
assert sha(rom)==read(folder/'build.json')['sha256']
image=CssRom(rom)
L=symbols(folder/'logfile.log')
table=compiled_file_table(image)
attrs={}
for name in ('BOWSER','GBOWSER','DRAGONITE'):
    base=L['Character.'+name+'_character_struct']
    main=bytes(table[image.word(base)].extract('data'))
    attr=image.word(base+0x60)
    def value(n):return round(struct.unpack_from('>f',main,attr+n)[0],4)
    attrs[name]={k:value(i) for k,i in zip(
        ('scale','weight','shield','jostle','center','closeup','zoom','base','upper','middle','width','ledgeX','ledgeY'),
        [0,0x68,0x74,0x80,0x8c,0x90,0x94,0x98,0x9c,0xa0,0xa8,0xac,0xb0])}
    print(name,attrs[name])
write(folder/'size.json',attrs)


g,d=attrs['GBOWSER'],attrs['DRAGONITE']
for key in ['center','closeup','base','ledgeY','upper']:
    assert d[key]>g[key],key
assert d['scale']==1.5 and d['width']==350 and d['ledgeX']==980
from roster import roster
rows=roster(folder)
for key in ('bind_height','idle_height'):
    assert rows['DRAGONITE'][key] > 1.20*rows['GBOWSER'][key],key
