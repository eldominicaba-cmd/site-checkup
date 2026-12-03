# site-checkup

Write a plain-language HTML report for one website you are allowed to review.

The report checks HTTPS, the certificate, browser-protection headers, cookie
flags, and a few public pages. It tells the owner what is missing and what to
change. It does not guess passwords, submit forms, change the site, or try to
break in.

A clear report is a baseline checkup. It is not a penetration test, and it does
not mean the site is free of other problems.

This project uses two other tools side by side:

- [baseline-audit](https://github.com/eldominicaba-cmd/baseline-audit) for transport and headers
- [page-snapshot](https://github.com/eldominicaba-cmd/page-snapshot) for titles, links, and form field names

## Permission

Get a written yes before you run this against someone else's site. A short
message is enough:

> I will fetch your public pages and check HTTPS and browser protections. I will
> not guess passwords, submit forms, or change anything. I will send you a
> written report of what I found.

Keep that message. Do not review a site because a stranger asked you to in chat.

## Install

Python 3.11 or newer. Put the three projects in the same folder:

```text
Projects/
  baseline-audit/
  page-snapshot/
  site-checkup/
```

From `site-checkup`:

```bash
python -m pip install certifi
python -m site_checkup --self-test
python -m site_checkup https://example.com --client "Example" --output checkup-report.html
```

Open `checkup-report.html` in a browser. Read every line before you send it to
anyone. If a sentence is wrong for that site, fix the sentence. Do not send a
report you cannot explain.

## Offer it as a service

One checkup of a small public site is a fair first paid job once you can
explain every item in the report. Charge a few hundred dollars, say exactly
which address you will fetch, and say that the result is a baseline checkup.

Do the work only after the written yes. Send the HTML file and a short note in
your own words. Offer to re-run the checkup after they make the changes.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | The report was written and the site could be reached |
| 1 | The report was written, but the site could not be fully reached |
| 2 | The command or the URL was rejected |

## Tests

```bash
python -m unittest discover -s tests -t . -v
```

`--self-test` reviews a local page, checks the plain-language HTTPS finding,
and checks that a planted password and cookie value never appear in the report.
