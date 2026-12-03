"""Report wording, escaping, and the offline checkup."""

from __future__ import annotations

import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from site_checkup.cli import main
from site_checkup.explain import plain, verdict
from site_checkup.report import redact_url, render_html
from site_checkup.run import Checkup


class _Finding:
    def __init__(self, check_id: str, status: str, title: str, detail: str) -> None:
        self.check_id = check_id
        self.status = status
        self.title = title
        self.detail = detail


class _Field:
    def __init__(self, name: str, field_type: str) -> None:
        self.name = name
        self.field_type = field_type


class _Form:
    def __init__(self) -> None:
        self.method = "POST"
        self.action = "https://shop.example/login?token=supersecretvalue"
        self.fields = [_Field("email", "text")]


class _Page:
    def __init__(self) -> None:
        self.url = "https://shop.example/account?token=supersecretvalue"
        self.status = 200
        self.title = "<Shop>"
        self.skipped = None
        self.error = None
        self.forms = [_Form()]


class ReportTests(unittest.TestCase):
    def test_plain_language_for_missing_https(self) -> None:
        why, fix = plain("https", "fail", "Final response is not HTTPS", "detail")
        self.assertIn("protected connection", why)
        self.assertIn("HTTPS", fix)

    def test_verdict_follows_the_worst_status(self) -> None:
        label, _summary = verdict([_Finding("https", "fail", "t", "d"), _Finding("csp", "warn", "t", "d")])
        self.assertEqual(label, "Needs attention")
        label, _summary = verdict([_Finding("csp", "warn", "t", "d")])
        self.assertEqual(label, "Worth improving")

    def test_report_escapes_html_and_drops_query_secrets(self) -> None:
        checkup = Checkup(
            requested_url="https://shop.example/?token=supersecretvalue",
            findings=[_Finding("https", "pass", "Final response uses HTTPS", "ok")],
            final_url="https://shop.example/?token=supersecretvalue",
            http_status=200,
            fetch_error=None,
            pages=[_Page()],
        )
        html = render_html(checkup, client="<Acme>")
        self.assertNotIn("supersecretvalue", html)
        self.assertIn("&lt;Shop&gt;", html)
        self.assertIn("&lt;Acme&gt;", html)
        self.assertNotIn("<Shop>", html)
        self.assertEqual(redact_url("https://shop.example/a?token=abc"), "https://shop.example/a")

    def test_self_test_passes(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main(["--self-test"])
        output = stdout.getvalue()
        self.assertEqual(code, 0, output)
        self.assertIn("Self-test passed.", output)
        self.assertNotIn("supersecretvalue", output)


if __name__ == "__main__":
    unittest.main()
