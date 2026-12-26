"""Keep the R52 selector on both the ordinary and pinned build paths."""
import hashlib
from pathlib import Path
import tempfile
import unittest

from scripts.cpu_attack_slots.install import FIXED, ROOT, SOURCE, install, restore_for_archive


class CpuAttackSlots(unittest.TestCase):
    def test_default_and_pinned_sources_match(self):
        key = 'smashremix_overwrite/AI.asm'
        source = (ROOT / key).read_bytes().replace(b'\r\n', b'\n')
        pinned = (ROOT / 'scripts/roster_r50/inputs.tsv').read_text(encoding='utf8')
        rows = [line.split('\t') for line in pinned.splitlines()]
        self.assertEqual([row for row in rows if row[1] == key], [[FIXED, key, key+'|crlf']])
        self.assertEqual(hashlib.sha256(source.replace(b'\n', b'\r\n')).hexdigest(), FIXED)

    def test_archived_source_upgrades_without_changing_the_archive(self):
        artifacts = ROOT / 'artifacts'
        artifacts.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=artifacts) as folder:
            work = Path(folder)
            archived = work / 'smashremix_overwrite/AI.asm'
            archived.parent.mkdir()
            current = (ROOT / 'smashremix_overwrite/AI.asm').read_text(encoding='utf8')
            archived.write_bytes(current.replace('\n', '\r\n').encode())
            restore_for_archive(work)
            generated = work / 'src/AI.asm'
            generated.parent.mkdir()
            generated.hardlink_to(archived)
            install(work)
            install(work)
            self.assertEqual(hashlib.sha256(archived.read_bytes()).hexdigest(), SOURCE)
            self.assertEqual(hashlib.sha256(generated.read_bytes()).hexdigest(), FIXED)
