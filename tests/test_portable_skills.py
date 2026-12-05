import base64
import json
import stat
import tempfile
import unittest
from pathlib import Path

import portable_skills
import profile


class PortableSkills(unittest.TestCase):
    def setUp(self):
        self.payload = b'---\nname: qa-fixture\ndescription: Check skill transfer.\n---\nExample only.\n'
        self.encoded = base64.urlsafe_b64encode(self.payload).decode().rstrip('=')
        self.skills = {provider: {'qa-fixture': self.encoded} for provider in portable_skills.ROOTS}
        self.capsule = {'schema': 1, 'skills': self.skills}

    def test_requires_encryption_at_both_boundaries(self):
        with self.assertRaisesRegex(ValueError, 'cifrado'):
            profile.seal(self.capsule, {'mode': 'plain'})
        envelope = dict(format='aguja-profile', schema=1, protection='plain', capsule=self.capsule)
        with self.assertRaisesRegex(ValueError, 'cifrado'):
            profile.open_capsule(json.dumps(envelope).encode())

    def test_rejects_bad_provider_paths_and_content(self):
        for skills in ({'other': {'valid': self.encoded}}, {'codex': {'../test': self.encoded}},
                       {'claude': {'valid': 'a'}}, {'codex': {'valid': 'Zml4dHVyZQ'}}):
            with self.subTest(skills=skills), self.assertRaises(ValueError):
                profile.validate({'schema': 1, 'skills': skills})

    def test_uses_native_roots_keeps_existing_files_and_ignores_symlinks(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            portable_skills.install(self.skills, home)
            for root in portable_skills.ROOTS.values():
                file = home / root / 'qa-fixture/SKILL.md'
                self.assertEqual(file.read_bytes(), self.payload)
                self.assertEqual(stat.S_IMODE(file.stat().st_mode), 0o600)
            file.write_text('local edit')
            elsewhere = home / 'outside'
            elsewhere.mkdir()
            (home / portable_skills.ROOTS['opencode'] / 'linked').symlink_to(elsewhere)
            portable_skills.install(self.skills | {'opencode': self.skills['opencode'] | {'linked': self.encoded}}, home)
            self.assertEqual(file.read_text(), 'local edit')
            self.assertFalse((elsewhere / 'SKILL.md').exists())
