#!/usr/bin/env python3
"""Write the forwarding pages for the old exact addresses that no edge pattern answers (PPY-f1df00, the 6.x move).

The edge serves pattern rules (web/projection.json ``redirects.patterns``) and nothing else, and the old host's exact rules
(web/legacy-redirect-rules.json, frozen) are not served since the move. An address a pattern answers correctly needs nothing; every
other exact 301 source with a page address (a directory) gets one forwarding page, a meta refresh plus a canonical link, at
``web/static-root/<path>/index.html``. The static copy publishes it, and ``/x/`` and ``/x/index.html`` both reach it.
Papyrus writes no redirect code; this is the one-time forwarding page of docs/story-public-ids.md, committed with the site.

    python3 bin/write_forwarding_pages.py          # write the pages
    python3 bin/write_forwarding_pages.py --check  # exit 1 if the committed pages differ from what would be written

Image links (/static/...) are files, not pages, and are not handled here. A page that the site renders is never written over:
the rendered pages are the authored pages, the section bases and the standalone pages named in web/projection.json.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

WEB = Path(__file__).resolve().parent.parent / "web"
STATIC_ROOT = WEB / "static-root"
MARKER = "<!-- anthus-redirect-stub -->"
PRODUCTION = "https://anth.us"
#: Pages the old site had that this site no longer has (checked on anth.us, 2026-12-24): an old address that named one stays a 404.
RETIRED_TARGETS = frozenset({
    "/articles/checkout-driver/", "/articles/marketo/", "/articles/menu-driver/", "/articles/paytronix/", "/articles/salesforce-marketing-cloud/",
    "/articles/salesforce/", "/articles/store-driver/", "/articles/ticket-driver-copilot/", "/articles/ticket-driver/", "/articles/ticketing-analysis/",
    "/articles/vault/", "/posts/page/6/", "/tags/integrations/",
})


def load():
    legacy = json.loads((WEB / "legacy-redirect-rules.json").read_text(encoding="utf-8"))
    patterns = json.loads((WEB / "projection.json").read_text(encoding="utf-8"))["redirects"]["patterns"]
    return legacy, patterns


def resolve(patterns, uri):
    """The target the edge's pattern rules give ``uri`` (first match wins), or None."""
    for entry in patterns:
        found = re.match(entry["pattern"], uri)
        if found:
            target = entry["to"]
            for number, group in enumerate(found.groups(), 1):
                target = target.replace(f"${number}", group or "")
            return target
    return None


def exact_rules(legacy):
    return {rule["source"]: rule["target"] for rule in legacy if rule["status"] == "301" and "<" not in rule["source"]}


def wanted(legacy, patterns):
    """{directory source: target} of the exact address that need a forwarding page."""
    pages = {}
    for source, target in exact_rules(legacy).items():
        if not source.endswith("/") or source.startswith("/static/"):
            continue
        if target not in RETIRED_TARGETS and resolve(patterns, source) != target:
            pages[source] = target
    return pages


def page(target):
    link = target if target.startswith("http") else PRODUCTION + target
    local = target if target.startswith("http") else target
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>This page has moved</title>\n'
        f'<link rel="canonical" href="{html.escape(link, quote=True)}">\n'
        f'<meta http-equiv="refresh" content="0; url={html.escape(local, quote=True)}">\n'
        '<meta name="robots" content="noindex">\n</head>\n<body>\n'
        f"{MARKER}\n<p>This page has moved to <a href=\"{html.escape(local, quote=True)}\">{html.escape(link)}</a>.</p>\n</body>\n</html>\n"
    )


def path_of(source):
    return STATIC_ROOT / unquote(source.strip("/")) / "index.html"


def existing():
    return {p for p in STATIC_ROOT.rglob("index.html") if MARKER in p.read_text(encoding="utf-8", errors="ignore")}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    arguments = parser.parse_args(argv)
    legacy, patterns = load()
    pages = wanted(legacy, patterns)
    expected = {path_of(source): page(target) for source, target in pages.items()}
    stale = sorted(existing() - set(expected))
    changed = sorted(p for p, body in expected.items() if not p.exists() or p.read_text(encoding="utf-8") != body)
    if arguments.check:
        for path in [*stale, *changed]:
            print(("stale " if path in stale else "differs ") + str(path.relative_to(WEB)), file=sys.stderr)
        return 1 if stale or changed else 0
    for path in stale:
        path.unlink()
    for path in changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(expected[path], encoding="utf-8")
    print(f"{len(expected)} forwarding pages ({len(changed)} written, {len(stale)} removed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
