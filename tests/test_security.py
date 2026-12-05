import hashlib
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from pydantic import ValidationError

from app.config import load_or_create_secret_key
from app.schemas import MonitorCreate
from app.services.auth import get_password_hash, needs_password_rehash, verify_password
from app.services.url_security import UnsafeMonitorURLError, validate_public_http_url


class PasswordSecurityTests(unittest.TestCase):
    def test_new_hash_is_salted_and_verifiable(self):
        password = "correct horse battery staple"
        first_hash = get_password_hash(password)
        second_hash = get_password_hash(password)

        self.assertNotEqual(first_hash, second_hash)
        self.assertTrue(verify_password(password, first_hash))
        self.assertFalse(verify_password("incorrect", first_hash))
        self.assertFalse(needs_password_rehash(first_hash))

    def test_legacy_sha256_hash_is_verified_and_marked_for_upgrade(self):
        password = "existing-password"
        legacy_hash = hashlib.sha256(password.encode()).hexdigest()

        self.assertTrue(verify_password(password, legacy_hash))
        self.assertTrue(needs_password_rehash(legacy_hash))


class SecretKeyTests(unittest.TestCase):
    def test_generated_secret_is_reused(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".secret_key"

            first_key = load_or_create_secret_key(path)
            second_key = load_or_create_secret_key(path)

            self.assertGreaterEqual(len(first_key), 32)
            self.assertEqual(first_key, second_key)


class MonitorUrlSecurityTests(unittest.TestCase):
    def test_rejects_non_http_schemes_and_private_hosts(self):
        for url in (
            "file:///etc/passwd",
            "http://localhost",
            "http://127.0.0.1",
            "http://[::1]/",
            "http://user:password@example.com",
        ):
            with self.subTest(url=url), self.assertRaises(UnsafeMonitorURLError):
                validate_public_http_url(url)

    def test_monitor_schema_rejects_private_ip_addresses(self):
        with self.assertRaises(ValidationError):
            MonitorCreate(name="local monitor", url="http://127.0.0.1")

    @patch("app.services.url_security.socket.getaddrinfo")
    def test_rejects_hostnames_resolving_to_private_addresses(self, getaddrinfo):
        getaddrinfo.return_value = [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.0.0.5", 80)),
        ]

        with self.assertRaises(UnsafeMonitorURLError):
            validate_public_http_url("https://monitor.example")

    @patch("app.services.url_security.socket.getaddrinfo")
    def test_accepts_public_hostnames(self, getaddrinfo):
        getaddrinfo.return_value = [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("8.8.8.8", 443)),
        ]

        self.assertEqual(
            validate_public_http_url("https://monitor.example/health"),
            "https://monitor.example/health",
        )


if __name__ == "__main__":
    unittest.main()