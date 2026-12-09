import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from verify_release import PUBLIC_PATHS, make_manifest, digest, check, public_url, verify


class VerificationTests(unittest.TestCase):
    def test_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in PUBLIC_PATHS:
                file = root / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(name.encode())
            self.assertEqual(make_manifest(root), {p: digest(p.encode()) for p in PUBLIC_PATHS})
            (root / 'extra').touch()
            with self.assertRaises(ValueError):
                make_manifest(root)

    def test_canonical_paths(self):
        base = 'https://example.com/resume/'
        self.assertEqual(public_url(base, 'index.html'), base)
        self.assertEqual(public_url(base, 'ru/index.html'), base + 'ru/')

    @patch('verify_release.fetch', return_value=b'old')
    def test_stale_http_200_fails(self, fetch):
        errors = check({'index.html': digest(b'new')}, 'https://example.com/', time.monotonic()+30)
        self.assertIn('SHA-256 mismatch', errors[0])

    @patch('verify_release.fetch', return_value=b'new')
    def test_exact_match_passes(self, fetch):
        self.assertEqual(check({'index.html': digest(b'new')}, 'https://example.com/', time.monotonic()+30), [])

    @patch('verify_release.fetch', side_effect=OSError('unavailable'))
    def test_network_failure(self, fetch):
        self.assertIn('unavailable', check({'index.html': digest(b'new')}, 'https://example.com/', time.monotonic()+30)[0])

    @patch('verify_release.check', side_effect=[['stale'], []])
    @patch('verify_release.time.sleep')
    def test_retry(self, sleep, check_mock):
        verify({p: digest(b'new') for p in PUBLIC_PATHS}, 'https://example.com/', 30)
        self.assertEqual(check_mock.call_count, 2)
