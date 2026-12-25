"""Save a reviewed, fully checked scoped package without changing the pinned roster."""
from pathlib import Path
import hashlib,json,sys,shutil
from stage import ROOT,sha,D
def digest(p):
    raw=p.read_bytes()
    if p.suffix.lower() in {'.asm','.txt','.md','.yaml','.json'}:raw=raw.replace(b'\r\n',b'\n')
    return hashlib.sha256(raw).hexdigest()
def save(v):
    out=D/v
    manifest=json.loads((out/'build.json').read_bytes())
    assert sha(out/manifest['rom'])==manifest['rom_sha256']
    src=out/'Zangief'
    for path,h in json.loads((out/'sources.json').read_bytes()).items():assert sha(src/path)==h,path
    for name in ['boot','hold','heap','attachments','releases','routes','contacts']:
        assert json.loads((out/(name+'.json')).read_bytes())
    target=ROOT/'extra_characters/_ZangiefCyclone'
    if target.exists():
        # Don't overwrite a new local edit or a different concurrent checkpoint.
        prior=json.loads((target/'package.json').read_bytes())
        assert len(sys.argv)==3 and prior['build']==sys.argv[2],prior['build']
        current=target/'Zangief'
        existing={p.relative_to(current).as_posix():digest(p) for p in current.rglob('*') if p.is_file()}
        assert existing==prior['files'],'The saved package has local edits'
        assert existing.keys()=={p.relative_to(src).as_posix() for p in src.rglob('*') if p.is_file()}
        for name in ['pair-checks','motion-review']:
            assert json.loads((out/(name+'.json')).read_bytes())
        shutil.copytree(target,out/'previous-checkpoint')
        for rel,h in existing.items():
            if digest(src/rel)!=h:shutil.copyfile(src/rel,current/rel)
    else:
        shutil.copytree(src,target/'Zangief')
    manifest['files']={p.relative_to(src).as_posix():digest(p) for p in sorted(src.rglob('*')) if p.is_file()}
    assert all(digest(target/'Zangief'/f)==h for f,h in manifest['files'].items())
    manifest['build']=v
    (target/'package.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
    print('Saved',len(manifest['files']),'files for',v)
if __name__=='__main__':save(sys.argv[1])
