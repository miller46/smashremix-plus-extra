"""Build only the generated people in a private copy of the locked appender."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import time

import yaml

from seed import BASE, ROOT


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, obj):
    path.write_text(json.dumps(obj,indent=2)+'\n',encoding='utf8',newline='\n')


def fit_hurtboxes(p):
    b,w,h = p['build'],p['waist'],p['head']
    boxes = []
    def box(j,level,grab,offset,size):
        boxes.append(dict(bone=j,height=level,grabbable=grab,offset=offset,size=[round(v) for v in size]))
    box(1,1,True,[0,-75,-10],[135*b,89,96*b])
    box(2,1,True,[0,22,round((w-1)*27)],[160*b,166,106*w])
    box(8,2,True,[6,39,17],[84*h,88*h,80*h])
    for j in (10,4):
        box(j,1,False,[52,0,0],[142,56*b,56*b])
    for j in (11,5):
        box(j,1,False,[60,0,0],[140,50*b,50*b])
    for j in (21,16):
        box(j,0,True,[78,0,0],[146,76*b,72*b])
    for j in (22,17):
        box(j,0,False,[93,0,0],[180,62*b,61*b])
    return boxes


def package(path):
    name = path.name
    person = json.loads((path/'person.json').read_bytes())
    rules = BASE/'rules'
    def expand(text):
        return text.replace('HUMANOID',name.upper()).replace('Humanoid',name).replace('humanoid',name.lower())
    for file in rules.rglob('*'):
        if file.is_file():
            target = path/expand(file.relative_to(rules).as_posix())
            target.parent.mkdir(exist_ok=True)
            text = expand(file.read_text(encoding='utf8'))
            if file.name=='config.yaml':
                cfg = yaml.safe_load(text)
                cfg['definitions']['select_pose'] = 4
                cfg['attributes'] = dict(size_multi=person['scale'],hurtboxes=fit_hurtboxes(person))
                text = yaml.safe_dump(cfg,sort_keys=False)
            target.write_text(text,encoding='utf8',newline='\n')
    assert 'sw t0,0x9DC(a0)' in (path/(name+'Grabs.asm')).read_text()
    bindings = json.loads((path/'animation_sources.json').read_bytes())
    assert set(bindings)=={f.stem for f in (path/'animations').glob('*.bin')}
    for slot,b in bindings.items():
        assert sha(path/'animations'/(slot+'.bin'))==b['sha256']
    write(path/'manifest.json',dict(library=sha(BASE/'motions.blend'),files={
        f.relative_to(path).as_posix():sha(f) for f in sorted(path.rglob('*'))
        if f.is_file() and f.name!='manifest.json'}))


def prepare(work):
    work.mkdir(parents=True)
    for d in ('extra_resources','extra_toggles','extra_imports','extra_graphics','templates',
              'smashremix/src','smashremix/assembler','smashremix_extra','smashremix_overwrite'):
        shutil.copytree(ROOT/d,work/d,ignore=shutil.ignore_patterns('__pycache__','.git','*.pyc'))
    for d in ('extra_stages','extra_characters','extra_music','scripts','smashremix/roms'):
        (work/d).mkdir(exist_ok=True)
    for file in ('character_appender.py','patch_extra.bat','SSB.py','ini.txt','main.asm',
                 'rdb.txt','version.txt','smashremix/roms/original.z64','smashremix/roms/ssb.rom'):
        shutil.copyfile(ROOT/file,work/file)


def run(out, version):
    if os.environ.get('BLITZ_HEAVY_LOCK_HELD')!='1':
        raise RuntimeError('Use scripts/heavy_resource.py')
    if not re.fullmatch('[A-Za-z0-9_-]+',version):
        raise ValueError(version)
    dest = out/version
    work = out/'workspace'
    if not work.exists():
        prepare(work)
    if not (work/'smashremix/build').exists():
        shutil.copytree(ROOT/'smashremix/build',work/'smashremix/build')
    for file in ('smashremix/main.asm','smashremix/roms/filename_overrides.txt'):
        shutil.copyfile(ROOT/file,work/file)
    input_delay = ROOT/'smashremix/src/InputDelay.asm'
    assert sha(ROOT/'src/InputDelay.asm')==sha(input_delay)==sha(work/'smashremix/src/InputDelay.asm')
    names = sorted(json.loads((BASE/'people.json').read_bytes()))
    dest.mkdir(exist_ok=True)
    rom = dest/('BaseHuman-'+version+'-SRAM96.z64')
    if rom.exists():
        raise FileExistsError(rom)
    for name in names:
        source = out/'fighters'/name
        package(source)
        shutil.copytree(source,work/'extra_characters'/name,dirs_exist_ok=True)
    assert sorted(p.name for p in (work/'extra_characters').iterdir())==names
    start = time.time()
    for label,cmd in [('append',[sys.executable,'-u','character_appender.py','--sram-profile','banked96']),
                      ('assemble',['cmd.exe','/d','/c','patch_extra.bat'])]:
        print(label,flush=True)
        with (dest/(label+'.log')).open('wb') as log:
            result = subprocess.run(cmd,cwd=work,stdout=log,stderr=subprocess.STDOUT,
                                    env=dict(os.environ,PYTHONUTF8='1'),timeout=420)
        text = (dest/(label+'.log')).read_text(encoding='utf8',errors='replace')
        if result.returncode:
            print(text[-1600:])
            raise RuntimeError((label,result.returncode))
        if label=='assemble':
            text = (work/'output.log').read_text(errors='replace')
            if 'Not enough SRAM!' in text:
                raise RuntimeError('SRAM allocation exceeded')
            ids = {}
            for n in names:
                assert re.search('Added Character: '+n,text,re.I)
                ids[n] = re.search(r'\b'+n+r' ID: (0x[0-9a-f]+)',text,re.I)[1]
            print(ids,flush=True)
    assert len(set(ids.values()))==len(names)
    assert sha(work/'src/InputDelay.asm')==sha(input_delay)
    for file in ('ssb64asm_extra.z64','logfile.log','output.log','build/sram-layout.json','src/File.asm'):
        source = work/file
        assert source.stat().st_mtime>=start-1
        shutil.copyfile(source,rom if file.endswith('.z64') else dest/source.name)
    write(dest/'build.json',dict(rom=rom.name,sha256=sha(rom),ids=ids,input_delay=sha(input_delay),
                                  packages={n:sha(out/'fighters'/n/'manifest.json') for n in names}))
    print(rom,sha(rom))


if __name__=='__main__':
    run(Path(sys.argv[1]).resolve(),sys.argv[2])
