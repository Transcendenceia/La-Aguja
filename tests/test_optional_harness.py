import hashlib
import io
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime'))
import optional_harness as h


class OptionalHarness(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.archive = self.root / 'archive.tgz'

    def test_no_prepared_payload_is_not_an_error(self):
        self.assertFalse(h.copy_prepared('claude', self.archive, '', self.root))
        self.assertFalse(self.archive.exists())

    def test_parts_reconstructed_only_if_pinned_hash_matches(self):
        data = b'a' * h.CHUNK_SIZE + b'tail'
        for index, chunk in enumerate((data[:h.CHUNK_SIZE], data[h.CHUNK_SIZE:])):
            (self.root / f'aguja-cli-claude-{index:02}.bin').write_bytes(chunk)
        expected = hashlib.sha512(data).hexdigest()
        self.assertTrue(h.copy_prepared('claude', self.archive, expected, self.root))
        self.assertEqual(self.archive.read_bytes(), data)
        self.archive.unlink()
        (self.root / 'aguja-cli-claude-01.bin').write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, 'hash'):
            h.copy_prepared('claude', self.archive, expected, self.root)

    def test_missing_part_and_symlink_are_rejected(self):
        part = self.root / 'aguja-cli-claude-01.bin'
        part.write_bytes(b'no-first-part')
        with self.assertRaisesRegex(ValueError, 'Faltan'):
            h.copy_prepared('claude', self.archive, '', self.root)
        self.archive.unlink()
        part.unlink()
        (self.root / 'aguja-cli-claude-00.bin').symlink_to('/dev/zero')
        with self.assertRaises(OSError):
            h.copy_prepared('claude', self.archive, '', self.root)

    def test_no_tar_paths_or_links_extracted(self):
        with tarfile.open(self.archive, 'w:gz') as package:
            regular = tarfile.TarInfo('package/claude')
            regular.size = 3
            package.addfile(regular, io.BytesIO(b'cli'))
            link = tarfile.TarInfo('antigravity')
            link.type = tarfile.SYMTYPE
            link.linkname = '/etc/shadow'
            package.addfile(link)
        out = self.root / 'cli'
        h.extract_binary(self.archive, 'package/claude', out)
        self.assertEqual(out.read_bytes(), b'cli')
        self.assertEqual(out.stat().st_mode & 0o777, 0o755)
        with self.assertRaisesRegex(ValueError, 'Binario no válido'):
            h.extract_binary(self.archive, 'antigravity', self.root / 'agy')
