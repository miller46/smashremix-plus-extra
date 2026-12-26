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
    _select(workspace, 'src/AI.asm', SOURCE, FIXED)


def restore_for_archive(workspace):
    """Reproduce the original R50/R51 ROM hashes in their private workspaces."""
    _select(workspace, 'smashremix_overwrite/AI.asm', FIXED, SOURCE, '--reverse')


def _select(workspace, relative, before, after, *options):
    workspace = Path(workspace).resolve()
    source = workspace / relative
    if not workspace.is_relative_to(ROOT/'artifacts') or source.resolve() != source:
        raise ValueError('Expected a private assembly workspace under artifacts')
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() == after:
        return
    if hashlib.sha256(raw).hexdigest() != before:
        raise ValueError('The AI source changed. Review the native and level 10 offsets before applying.')
    # Stage separately so a failed patch cannot change the input or a hard-linked sibling.
    with tempfile.TemporaryDirectory(dir=workspace) as tmp:
        stage = Path(tmp)
        (stage/'src').mkdir()
        edited = stage/'src/AI.asm'
        edited.write_bytes(raw.replace(b'\r\n', b'\n'))
        subprocess.run(['git', '-c', 'core.autocrlf=false', 'apply', *options,
                        '--directory='+stage.relative_to(ROOT).as_posix(), '-'],
                       cwd=ROOT, input=PATCH.read_bytes(), check=True)
        edited.write_bytes(edited.read_bytes().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n'))
        if hashlib.sha256(edited.read_bytes()).hexdigest() != after:
            raise ValueError('Unexpected patched AI source')
        os.replace(edited, source)


if __name__ == '__main__':
    install(sys.argv[1])
