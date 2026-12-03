"""Build a checkup from a local page that plants a secret value."""

from __future__ import annotations

import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from site_checkup.report import render_html
from site_checkup.run import run_checkup

_SECRET = "supersecretvalue"


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/robots.txt":
            body = b"User-agent: *\nDisallow: /private\n"
            self._send(body, "text/plain")
            return
        html = f"""<!doctype html>
<html><head><title>Shop</title></head><body>
<h1>Shop</h1>
<a href="/private?token={_SECRET}">Private</a>
<form method="post" action="/login">
<input type="hidden" name="csrf" value="{_SECRET}">
<input type="text" name="email">
<input type="password" name="password" value="{_SECRET}">
</form>
</body></html>""".encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Set-Cookie", f"session={_SECRET}")
        self.send_header("Content-Length", str(len(html)))
        self.end_headers()
        self.wfile.write(html)

    def _send(self, body: bytes, content_type: str) -> None:
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        return


class _Server(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def run_self_test() -> int:
    server = _Server(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        port = server.server_address[1]
        checkup = run_checkup(f"http://127.0.0.1:{port}/?token={_SECRET}", pages=3, timeout=5, delay=0)
        html = render_html(checkup, client="Local Fixture")
        problems = []
        if "Needs attention" not in html:
            problems.append("expected a needs-attention verdict for plain HTTP")
        if "Turn on HTTPS" not in html:
            problems.append("plain-language HTTPS fix was missing")
        if _SECRET in html:
            problems.append("a planted secret appeared in the report")
        if "email (text)" not in html or "password (password)" not in html:
            problems.append("form field names were missing")
        handle = tempfile.NamedTemporaryFile(prefix="site-checkup-", suffix=".html", delete=False)
        path = Path(handle.name)
        handle.close()
        path.write_text(html, encoding="utf-8")
        print(f"Self-test report: {path}")
        if problems:
            print("Self-test failed:")
            for problem in problems:
                print(f"- {problem}")
            return 1
        print("\nSelf-test passed.")
        return 0
    finally:
        server.shutdown()
        server.server_close()
