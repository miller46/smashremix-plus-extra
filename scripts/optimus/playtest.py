"""Build, inspect and replay one scoped revision under one heavy-resource lease."""
from pathlib import Path
import os
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def step(name, *args):
    subprocess.run([sys.executable, '-u', str(HERE / (name+'.py')), *args], check=True, timeout=950)


if __name__ == '__main__':
    assert os.getenv('BLITZ_HEAVY_LOCK_HELD') == '1'
    version, mode = sys.argv[1:]
    if mode != 'verify':
        step('pass_prime', version, mode)
    else:
        step('check_prime', version)
    # Run the independent collision replay even when a comparison fails.
    reports = ['compare', 'scene_test']
    if mode in ('author', 'reopen'):
        reports.insert(0, 'reach')
    failures = []
    for name in reports:
        try:
            step(name, version)
        except subprocess.SubprocessError as error:
            print(error,flush=True)
            failures.append(name)
    if failures:
        raise RuntimeError(f'Failed checks {failures}')
