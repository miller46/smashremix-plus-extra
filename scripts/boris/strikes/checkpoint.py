"""Store just the fighter delta from the pinned R50 inputs. Verify before use."""
from package import D,ROOT,sha,read,save
import os, shutil, subprocess, sys

STORE=ROOT/'roster/boris-strikes'


def baseline():
    files={}
    for line in (ROOT/'scripts/roster_r50/inputs.tsv').read_text().splitlines():
        digest,key,source=line.split('\t')
        if key.startswith('extra_characters/Boris/'):
            path,_,mode=(key if source=='-' else source).partition('|')
            assert mode in ('','crlf')
            files[key.split('/',2)[2]]=(digest,path,mode)
    return files


def restore(folder):
    package=folder/'Boris'
    inputs=read(STORE/'sources.json')
    original=baseline()
    package.mkdir(parents=True)
    for k,wanted in inputs.items():
        target=package/k
        target.parent.mkdir(parents=True,exist_ok=True)
        if (STORE/'Boris'/k).is_file():
            source=STORE/'Boris'/k
            shutil.copyfile(source,target)
        else:
            expected,path,mode=original[k]
            assert expected==wanted,k
            source=ROOT/path
            if source.exists() and sha(source)==wanted:
                shutil.copyfile(source,target)
            else:
                data=subprocess.check_output(['git','cat-file','blob','HEAD:'+path],cwd=ROOT)
                if mode=='crlf':data=data.replace(b'\n',b'\r\n')
                target.write_bytes(data)
        assert sha(target)==wanted,k
    save(folder/'sources.json',inputs)
    print('Verified',len(inputs),'Boris inputs in',package)


def freeze(folder):
    original=baseline()
    package=folder/'Boris'
    inputs=read(folder/'sources.json')
    assert set(original)<=set(inputs)
    assert {p.relative_to(package).as_posix():sha(p) for p in package.rglob('*') if p.is_file()}==inputs
    (STORE/'Boris').mkdir(parents=True)
    # This is a byte-exact overlay, including inherited R53 line endings.
    (STORE/'.gitattributes').write_text(
        'Boris/** -text whitespace=cr-at-eol\n'
        'Boris/BorisLifecycle.asm whitespace=cr-at-eol,-blank-at-eof\n')
    for k,wanted in inputs.items():
        if k in original and original[k][0]==wanted:continue
        target=STORE/'Boris'/k
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(package/k,target)
        assert sha(target)==wanted
    save(STORE/'sources.json',inputs)


if __name__=='__main__':
    assert __debug__ and os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    {'freeze':freeze,'restore':restore}[sys.argv[1]](D/sys.argv[2])
