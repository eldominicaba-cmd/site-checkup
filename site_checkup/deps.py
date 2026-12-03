"""Import the two local tools, including side-by-side checkouts."""

from __future__ import annotations

import sys
from pathlib import Path


def load_tools():
    _add_sibling_paths()
    from baseline_audit.fetch import fetch_url
    from baseline_audit.grade import grade
    from page_snapshot.crawl import MAX_PAGES, collect

    return fetch_url, grade, collect, MAX_PAGES


def _add_sibling_paths() -> None:
    projects = Path(__file__).resolve().parents[2]
    for name in ("baseline-audit", "page-snapshot"):
        path = projects / name
        if path.is_dir():
            entry = str(path)
            if entry not in sys.path:
                sys.path.insert(0, entry)
