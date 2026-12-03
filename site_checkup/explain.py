"""Turn technical checks into language a site owner can act on."""

from __future__ import annotations

# (check id, status) -> (why it matters, what to change)
_COPY: dict[tuple[str, str], tuple[str, str]] = {
    ("https", "fail"): (
        "Visitors can reach the site without a protected connection. Someone on the same network can change what those visitors see.",
        "Turn on HTTPS with your host and redirect every http address to https.",
    ),
    ("https", "pass"): (
        "The page we reached was served over HTTPS.",
        "Keep the certificate renewed and keep the redirect from http in place.",
    ),
    ("downgrade", "fail"): (
        "A redirect sent the browser from a protected address back to an unprotected one.",
        "Make every redirect stay on HTTPS.",
    ),
    ("tls", "fail"): (
        "The browser cannot trust this certificate, or it is expired or about to expire. Visitors will see a warning.",
        "Renew or replace the certificate with your host. Use a certificate signed by a public authority.",
    ),
    ("tls", "warn"): (
        "The certificate is close to expiring or its end date could not be read.",
        "Renew it before the end date so visitors do not get a warning.",
    ),
    ("tls", "pass"): (
        "The certificate is trusted and is not close to expiring.",
        "No change needed. Renew it before the end date.",
    ),
    ("hsts", "fail"): (
        "Browsers are not being told to stay on HTTPS. A visitor can still be sent to the unprotected address.",
        "Send Strict-Transport-Security on HTTPS responses, with max-age of at least 15552000.",
    ),
    ("hsts", "warn"): (
        "HTTPS is locked in, but the lock expires sooner than six months.",
        "Raise the Strict-Transport-Security max-age to at least 15552000.",
    ),
    ("hsts", "pass"): (
        "Browsers are told to stay on HTTPS.",
        "No change needed.",
    ),
    ("content-type-options", "fail"): (
        "Browsers are allowed to guess what a file is. A downloaded file can be treated as a program.",
        "Add the header X-Content-Type-Options: nosniff.",
    ),
    ("content-type-options", "pass"): (
        "Browsers are told not to guess file types.",
        "No change needed.",
    ),
    ("framing", "fail"): (
        "Another website can place your page inside a hidden frame and trick a visitor into clicking it.",
        "Add Content-Security-Policy frame-ancestors 'none', or X-Frame-Options: DENY.",
    ),
    ("framing", "warn"): (
        "Framing is limited by an old header that browsers are dropping.",
        "Prefer Content-Security-Policy frame-ancestors 'none'.",
    ),
    ("framing", "pass"): (
        "Other sites are not allowed to frame this page.",
        "No change needed.",
    ),
    ("csp", "warn"): (
        "There is no strong rule for what the page is allowed to load. A content-injection bug would have more room to run.",
        "Add a Content-Security-Policy that allows only the scripts and images the site needs.",
    ),
    ("csp", "pass"): (
        "A Content-Security-Policy is present and does not allow the riskiest script settings.",
        "No change needed. Review the policy when you add a new script host.",
    ),
    ("referrer-policy", "fail"): (
        "The browser sends the full page address, including the path and query, to other sites.",
        "Set Referrer-Policy to no-referrer or strict-origin-when-cross-origin.",
    ),
    ("referrer-policy", "warn"): (
        "The browser is not given a clear rule for how much of the page address to share.",
        "Set Referrer-Policy to strict-origin-when-cross-origin.",
    ),
    ("referrer-policy", "pass"): (
        "The browser has a Referrer-Policy.",
        "No change needed.",
    ),
    ("disclosure", "warn"): (
        "The response names the software, and sometimes the version, that is running the site.",
        "Remove version details from the Server and X-Powered-By headers where the host allows it.",
    ),
    ("disclosure", "pass"): (
        "The response does not advertise a software version.",
        "No change needed.",
    ),
    ("cookie-secure", "fail"): (
        "A cookie can be sent over an unprotected connection.",
        "Add the Secure flag to every cookie.",
    ),
    ("cookie-secure", "warn"): (
        "Cookies are missing the Secure flag. Add it when the site is on HTTPS.",
        "Add the Secure flag before you rely on these cookies.",
    ),
    ("cookie-secure", "pass"): (
        "Cookies are marked Secure.",
        "No change needed.",
    ),
    ("cookie-httponly", "warn"): (
        "JavaScript on the page can read one or more cookies. Session cookies should not be readable by scripts.",
        "Add HttpOnly to session cookies.",
    ),
    ("cookie-httponly", "pass"): (
        "Cookies are marked HttpOnly.",
        "No change needed.",
    ),
    ("cookie-samesite", "warn"): (
        "One or more cookies do not say whether other websites may send them.",
        "Set SameSite to Lax or Strict, unless a payment or login flow from another site requires None and Secure.",
    ),
    ("cookie-samesite", "pass"): (
        "Cookies set SameSite.",
        "No change needed.",
    ),
    ("permissions-policy", "info"): (
        "The site does not say which browser features, such as the camera, are turned off.",
        "Optional. Add Permissions-Policy if the site does not need those features.",
    ),
    ("permissions-policy", "pass"): (
        "A Permissions-Policy is present.",
        "No change needed.",
    ),
    ("cookies", "info"): (
        "This response did not set a cookie.",
        "No change needed for this response.",
    ),
    ("http-status", "warn"): (
        "The server returned an error page. The notes above may describe that error page rather than the real site.",
        "Open the address in a browser and fix the error, then run the checkup again.",
    ),
    ("http-status", "pass"): (
        "The server returned a normal response.",
        "No change needed.",
    ),
    ("fetch", "fail"): (
        "The checkup could not complete the request, so the rest of the header checks were not run.",
        "Confirm the address, the DNS name, and that this computer is allowed to reach the site. Then run the checkup again.",
    ),
}


def plain(check_id: str, status: str, title: str, detail: str) -> tuple[str, str]:
    found = _COPY.get((check_id, status))
    if found:
        return found
    return title, detail


def verdict(findings: list) -> tuple[str, str]:
    """Return a short label and a sentence for the top of the report."""
    statuses = {finding.status for finding in findings}
    if "fail" in statuses:
        return (
            "Needs attention",
            "At least one protection is missing. Fix the items in that section before treating this site as ready for customers.",
        )
    if "warn" in statuses:
        return (
            "Worth improving",
            "Nothing in this baseline failed. A few protections are weaker than they should be.",
        )
    return (
        "No baseline failures",
        "The checks in this baseline passed or were notes. This is not a full security review.",
    )
