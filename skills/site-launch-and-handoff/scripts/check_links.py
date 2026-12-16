#!/usr/bin/env python3
"""Find broken links and files on a site.

Crawls pages on the same site (up to --max-pages), then checks every link,
image, script and stylesheet it found. Reports anything that errors or returns
HTTP 400+. Also lists phone (tel:) and email (mailto:) links so you can confirm
they are right.

Examples:
  python3 check_links.py https://example.com
  python3 check_links.py example.com --max-pages 10 --skip-external
"""
import argparse
import concurrent.futures as cf
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _web import crawl, fetch, normalize_url, same_site  # noqa: E402


def check(url):
    res = fetch(url, method="HEAD", timeout=15)
    # Many servers reject HEAD; retry those with GET before calling it broken.
    if res["error"] or (res["status"] and res["status"] >= 400):
        res = fetch(url, method="GET", max_bytes=2048, timeout=20)
    return url, res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", help="site URL or bare domain")
    ap.add_argument("--max-pages", type=int, default=30, help="most pages to crawl (default 30)")
    ap.add_argument("--skip-external", action="store_true", help="only check links on this site")
    args = ap.parse_args()

    start = normalize_url(args.url)
    found = {}       # target -> set of pages it appears on
    tel, mail = set(), set()
    pages = 0
    print(f"Crawling {start} (up to {args.max_pages} pages)...")
    for page_url, res, page in crawl(start, args.max_pages):
        pages += 1
        if page is None:
            if res["error"]:
                found.setdefault(page_url, set()).add("(crawl)")
            continue
        for href, _tag in page.links:
            href = href.strip()
            low = href.lower()
            if low.startswith("tel:"):
                tel.add(href[4:])
                continue
            if low.startswith("mailto:"):
                mail.add(href[7:].split("?")[0])
                continue
            if low.startswith(("javascript:", "data:", "#", "sms:")) or not href:
                continue
            full = urllib.parse.urljoin(res["final_url"], href).split("#")[0]
            if not full.startswith("http"):
                continue
            if args.skip_external and not same_site(full, start):
                continue
            found.setdefault(full, set()).add(page_url)

    print(f"Crawled {pages} page(s); checking {len(found)} unique link(s)...")
    broken = []
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        for url, res in pool.map(check, sorted(found)):
            if res["error"] or (res["status"] and res["status"] >= 400):
                broken.append((url, res["error"] or f"HTTP {res['status']}", sorted(found[url])))

    if broken:
        print(f"\nBROKEN ({len(broken)}):")
        for url, why, where in broken:
            print(f"  {why:<14} {url}")
            for w in where[:3]:
                print(f"                 on {w}")
    else:
        print("\nNo broken links found.")
    print("\nPhone links: " + (", ".join(sorted(tel)) if tel else "NONE FOUND (add a tap-to-call tel: link)"))
    print("Email links: " + (", ".join(sorted(mail)) if mail else "none"))
    sys.exit(1 if broken else 0)


if __name__ == "__main__":
    main()
