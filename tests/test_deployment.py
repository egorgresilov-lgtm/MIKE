import json
import os
import unittest
from html.parser import HTMLParser
from urllib.error import HTTPError
from urllib.parse import urljoin, urlparse
from urllib.parse import urlencode
from urllib.request import Request, urlopen


BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://127.0.0.1:3000").rstrip("/")


class FrontendAssetParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.root_found = False
        self.script_sources = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "div" and attributes.get("id") == "root":
            self.root_found = True
        if tag == "script" and attributes.get("src"):
            self.script_sources.append(attributes["src"])


def get_response(url):
    with urlopen(url, timeout=10) as response:
        return response.status, response.read()


class DeploymentSmokeTests(unittest.TestCase):
    def test_backend_health(self):
        status, body = get_response(f"{BACKEND_URL}/health")

        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {"status": "ok"})

    def test_backend_root_advertises_api(self):
        status, body = get_response(f"{BACKEND_URL}/")
        payload = json.loads(body)

        self.assertEqual(status, 200)
        self.assertEqual(payload.get("name"), "AppMonitor")
        self.assertTrue({"monitors", "checks", "alerts"}.issubset(payload["endpoints"]))

    def test_protected_api_routes_reject_anonymous_requests(self):
        for path in ("/monitors/", "/monitors/stats", "/checks/", "/alerts/", "/auth/me"):
            with self.subTest(path=path):
                try:
                    status, _ = get_response(f"{BACKEND_URL}{path}")
                    challenge = None
                except HTTPError as error:
                    status = error.code
                    challenge = error.headers.get("WWW-Authenticate")
                    error.close()

                self.assertEqual(status, 401)
                self.assertEqual(challenge, "Bearer")

    def test_login_rejects_unknown_credentials(self):
        request = Request(
            f"{BACKEND_URL}/auth/login",
            data=urlencode({
                "username": "security-test-invalid-user",
                "password": "not-a-real-password",
            }).encode(),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )

        with self.assertRaises(HTTPError) as response:
            urlopen(request, timeout=10)

        response.exception.close()
        self.assertEqual(response.exception.code, 401)

    def test_backend_sets_security_headers(self):
        with urlopen(f"{BACKEND_URL}/health", timeout=10) as response:
            self.assertEqual(response.headers.get("X-Content-Type-Options"), "nosniff")
            self.assertEqual(response.headers.get("X-Frame-Options"), "DENY")
            self.assertEqual(response.headers.get("Referrer-Policy"), "no-referrer")
            self.assertEqual(
                response.headers.get("Content-Security-Policy"),
                "default-src 'none'; frame-ancestors 'none'",
            )
            self.assertEqual(
                response.headers.get("Permissions-Policy"),
                "camera=(), microphone=(), geolocation=()",
            )

    def test_frontend_serves_react_entrypoint(self):
        status, body = get_response(FRONTEND_URL)
        parser = FrontendAssetParser()
        parser.feed(body.decode("utf-8"))

        self.assertEqual(status, 200)
        self.assertTrue(parser.root_found, "Frontend HTML is missing the React root element")

        local_scripts = [
            source
            for source in parser.script_sources
            if not urlparse(source).scheme and not urlparse(source).netloc
        ]
        self.assertTrue(local_scripts, "Frontend HTML does not reference a local JavaScript entrypoint")

        asset_url = urljoin(f"{FRONTEND_URL}/", local_scripts[0])
        asset_status, asset_body = get_response(asset_url)
        self.assertEqual(asset_status, 200)
        self.assertTrue(asset_body, "Frontend JavaScript entrypoint is empty")


if __name__ == "__main__":
    unittest.main()