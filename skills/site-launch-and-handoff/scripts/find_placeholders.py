#!/usr/bin/env python3
"""Find leftover placeholder text on a site before launch.

Crawls same-site pages and flags things like [PHONE], [STUDIO NAME], lorem ipsum,
TODO, 555 phone numbers, example.com emails, "Your Business Name" and similar
template text. Checks the visible text and also titles, meta tags and links.

Examples:
  python3 find_placeholders.py https://example.com
  python3 find_placeholders.py example.com --max-pages 10 --extra "Acme Plumbing"
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _web import crawl, normalize_url, visible_text  # noqa: E402

PATTERNS = [
    (r"\[[A-Z][A-Z0-9 _/&-]{2,40}\]", "bracket placeholder"),
    (r"\{\{\s*[\w.]+\s*\}\}", "unfilled template tag"),
    (r"lorem ipsum|dolor sit amet|consectetur adipiscing", "lorem ipsum"),
    (r"\bTODO\b|\bTBD\b|\bFIXME\b|\bXXX\b", "TODO note"),
    (r"\(?\b\d{3}\)?[\s.-]?555[\s.-]?\d{4}\b", "555 phone number"),
    (r"(?:000|123)[\s.-]?(?:000|456)[\s.-]?(?:0000|7890)", "fake phone number"),
    (r"[\w.+-]+@(?:example|test|domain|yourdomain|email)\.(?:com|org|net)", "placeholder email"),
    (r"your (?:business|company) name|business name here|company name here|insert [a-z ]{2,30} here|placeholder", "template text"),
    (r"123 Main St", "placeholder address"),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", help="site URL or bare domain")
    ap.add_argument("--max-pages", type=int, default=30, help="most pages to crawl (default 30)")
    ap.add_argument("--extra", action="append", default=[],
                    help="extra text to flag, e.g. an old client's name (can repeat)")
    args = ap.parse_args()

    pats = [(re.compile(p, re.I), why) for p, why in PATTERNS]
    pats += [(re.compile(re.escape(x), re.I), "custom") for x in args.extra]
    hits, pages, failed = [], 0, []
    for url, res, page in crawl(normalize_url(args.url), args.max_pages):
        if page is None:
            if res["error"]:
                failed.append((url, res["error"]))
            continue
        pages += 1
        sources = [("text", visible_text(res["body"])), ("title", page.title)]
        sources += [(f"meta {k}", v) for k, v in page.meta.items()]
        sources += [("link", h) for h, _ in page.links]
        seen = set()
        for where, text in sources:
            for rx, why in pats:
                for mt in rx.finditer(text or ""):
                    snippet = text[max(0, mt.start() - 30): mt.end() + 30].strip()
                    k = (why, mt.group(0).lower())
                    if k in seen:
                        continue
                    seen.add(k)
                    hits.append((url, why, where, mt.group(0), snippet))

    print(f"Checked {pages} page(s).")
    for url, err in failed:
        print(f"  Could not load {url}: {err}")
    if pages == 0:
        print("No pages could be read, so nothing was checked.")
        sys.exit(2)
    if not hits:
        print("No placeholder text found.")
        sys.exit(0)
    print(f"\nFOUND {len(hits)} possible placeholder(s):")
    for url, why, where, match, snippet in hits:
        print(f"  {why:<22} {match!r}  ({where})")
        print(f"      on {url}")
        print(f"      ...{snippet}...")
    sys.exit(1)


if __name__ == "__main__":
    main()
