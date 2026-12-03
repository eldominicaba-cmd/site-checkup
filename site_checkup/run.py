"""Run a header baseline and a small public-page read."""

from __future__ import annotations

from dataclasses import dataclass, field

from site_checkup.deps import load_tools


@dataclass
class Checkup:
    requested_url: str
    findings: list
    final_url: str | None
    http_status: int | None
    fetch_error: str | None
    pages: list
    page_notes: list[str] = field(default_factory=list)
    invalid: bool = False


def run_checkup(url: str, pages: int = 1, timeout: float = 10.0, delay: float = 0.0) -> Checkup:
    fetch_url, grade, collect, _max_pages = load_tools()
    audited = fetch_url(url, timeout=timeout)
    findings = grade(audited)
    rejected = audited.error in {
        "Only http and https URLs can be assessed",
        "Remove credentials from the URL before running a check",
        "URL is empty",
        "URL is too long",
        "URL contains control characters",
        "URL is missing a host",
    }
    pages_result = collect(url, pages=pages, timeout=timeout, delay=delay)
    return Checkup(
        requested_url=url,
        findings=findings,
        final_url=audited.final_url,
        http_status=audited.status,
        fetch_error=audited.error,
        pages=pages_result.pages,
        page_notes=list(pages_result.notes),
        invalid=rejected or pages_result.invalid,
    )
