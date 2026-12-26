"""Run the reference suite with the aligned bonus table check from this tree."""
from pathlib import Path
import sys
import unittest

root = Path(__file__).resolve().parents[2]
fixture = Path(sys.argv.pop(1))
assert fixture.resolve() == Path.cwd()
sys.path[0] = str(fixture)
import tests
import tests.test_css_preview_runtime as css

path = root/'tests/test_css_preview_runtime.py'
old = Path(css.__file__).read_text(encoding='utf8')
new = path.read_text(encoding='utf8')
start = '                    roster=self.address(\'bonus_chars\')'
end = '                    # Compare the byte-table extent'
assert old.split(start)[0] == new.split(start)[0]
assert old.split(end)[1] == new.split(end)[1]
exec(compile(new, str(path), 'exec'), vars(css))
unittest.main(module=None)
