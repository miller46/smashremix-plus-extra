"""Install the CPU slot overlay after appending a private roster, before bass."""
from pathlib import Path
import hashlib
import os
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PATCH = Path(__file__).with_name('AI.patch')
SOURCE = '680e1c6894c5c2c819479b75826223d7a81c325727a994b4b05c199755bb58af'
FIXED = '80cb6f33cc4fe1a117b2314ea57c22fa6891d19d0e8d93f37b3e1fa95f4320a5'


def install(workspace):
    workspace = Path(workspace).resolve()
    source = workspace / 'src/AI.asm'
    if not workspace.is_relative_to(ROOT/'artifacts') or source.resolve().parent != workspace/'src':
        raise ValueError('Expected a private assembly workspace under artifacts')
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() == FIXED:
        return
    if hashlib.sha256(raw).hexdigest() != SOURCE:
        raise ValueError('The AI source changed. Review the native and level 10 offsets before applying.')
    # Stage separately so a failed patch cannot change the input or a hard-linked sibling.
    with tempfile.TemporaryDirectory(dir=workspace) as tmp:
        stage = Path(tmp)
        (stage/'src').mkdir()
        edited = stage/'src/AI.asm'
        edited.write_bytes(raw.replace(b'\r\n', b'\n'))
        subprocess.run(['git', 'apply', '--directory='+stage.relative_to(ROOT).as_posix(), '-'],
                       cwd=ROOT, input=PATCH.read_bytes(), check=True)
        if hashlib.sha256(edited.read_bytes()).hexdigest() != FIXED:
            raise ValueError('Unexpected patched AI source')
        os.replace(edited, source)


if __name__ == '__main__':
    install(sys.argv[1])
