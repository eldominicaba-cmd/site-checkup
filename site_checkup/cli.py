"""Command line entry point."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from site_checkup import __version__
from site_checkup.report import render_html, render_summary
from site_checkup.run import run_checkup
from site_checkup.selftest import run_self_test


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="site-checkup",
        description="Write a plain-language checkup for one site you are allowed to review.",
    )
    parser.add_argument("url", nargs="?", help="http or https URL the owner gave you permission to review")
    parser.add_argument("--client", default="the site owner", help="Name printed at the top of the report")
    parser.add_argument("--pages", type=int, default=1, help="Public same-site pages to read, from 1 to 10")
    parser.add_argument("--timeout", type=float, default=10.0, help="Per-request timeout in seconds")
    parser.add_argument("--delay", type=float, default=0.25, help="Seconds between page reads after the first")
    parser.add_argument("--output", default="checkup-report.html", help="Where to write the HTML report")
    parser.add_argument("--self-test", action="store_true", help="Review a local fixture and exit")
    parser.add_argument("--version", action="version", version=f"site-checkup {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.self_test:
        return run_self_test()
    if not args.url:
        parser.print_help(sys.stderr)
        return 2
    if args.pages < 1 or args.timeout <= 0 or args.delay < 0:
        print("Pages must be at least 1, timeout must be greater than 0, and delay cannot be negative.", file=sys.stderr)
        return 2

    checkup = run_checkup(args.url, pages=args.pages, timeout=args.timeout, delay=args.delay)
    if checkup.invalid:
        detail = checkup.fetch_error or "The URL could not be reviewed."
        print(detail, file=sys.stderr)
        return 2

    output = Path(args.output)
    if output.parent != Path(".") and not output.parent.exists():
        print(f"Output folder does not exist: {output.parent}", file=sys.stderr)
        return 2
    html = render_html(checkup, client=args.client)
    output.write_text(html, encoding="utf-8")
    print(render_summary(checkup, str(output)))
    if checkup.fetch_error:
        return 1
    return 0
