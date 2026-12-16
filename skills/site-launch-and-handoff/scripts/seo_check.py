#!/usr/bin/env python3
"""Check a page's SEO and launch basics.

Looks at: HTTPS and redirects (http -> https, www vs non-www), page title,
meta description, mobile viewport, language, canonical link, favicon,
social share tags (og:title, og:image), LocalBusiness JSON-LD (name, phone,
address), H1 count, and images missing alt text.

Examples:
  python3 seo_check.py https://example.com
  python3 seo_check.py example.com/contact
"""
import argparse
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _web import fetch, normalize_url, parse  # noqa: E402

LOCAL_TYPES = {"localbusiness", "homeandconstructionbusiness", "plumber", "electrician", "roofingcontractor",
               "housepainter", "hvacbusiness", "locksmith", "movingcompany", "generalcontractor",
               "restaurant", "foodestablishment", "barbershop", "beautysalon", "hairsalon", "dryCleaningorlaundry",
               "autorepair", "automotivebusiness", "professionalservice", "cleaningservice", "store"}

results = []


def report(status, label, detail=""):
    results.append(status)
    print(f"  [{status}] {label}" + (f": {detail}" if detail else ""))


def flatten_jsonld(raw_blocks):
    items = []
    for raw in raw_blocks:
        try:
            data = json.loads(raw)
        except Exception:
            items.append({"_invalid": True})
            continue
        stack = data if isinstance(data, list) else [data]
        while stack:
            d = stack.pop()
            if isinstance(d, dict):
                if "@graph" in d:
                    stack.extend(d["@graph"] if isinstance(d["@graph"], list) else [d["@graph"]])
                items.append(d)
            elif isinstance(d, list):
                stack.extend(d)
    return items


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", help="page URL or bare domain")
    args = ap.parse_args()

    url = normalize_url(args.url)
    res = fetch(url)
    print(f"SEO and launch basics for {url}")
    if res["error"] and not res["body"]:
        print(f"  [FIX ] Page did not load: {res['error']}")
        sys.exit(1)
    final = res["final_url"]
    host = urllib.parse.urlparse(final).hostname or ""

    print("\nDomain and HTTPS")
    report("PASS" if final.startswith("https://") else "FIX ", "Loads over HTTPS", final)
    http = fetch("http://" + host + "/", method="GET", max_bytes=1024)
    if http["error"] and http["status"] is None:
        report("INFO", "http:// version", f"could not test ({http['error'][:60]})")
    else:
        report("PASS" if http["final_url"].startswith("https://") else "FIX ", "http:// redirects to https://", http["final_url"])
    other = host[4:] if host.startswith("www.") else "www." + host
    alt = fetch("https://" + other + "/", max_bytes=1024)
    ok = not alt["error"] and (urllib.parse.urlparse(alt["final_url"]).hostname or "") == host
    report("PASS" if ok else "FIX ", f"{other} reaches the same site",
           alt["final_url"] if not alt["error"] else alt["error"][:80])

    page = parse(res["body"])
    m = page.meta
    print("\nPage basics")
    title = page.title.strip()
    report("PASS" if 15 <= len(title) <= 65 else ("FIX " if not title else "WARN"), "Title",
           f"{title!r} ({len(title)} chars, aim 15-65)" if title else "missing")
    desc = m.get("description", "").strip()
    report("PASS" if 70 <= len(desc) <= 160 else ("FIX " if not desc else "WARN"), "Meta description",
           f"{len(desc)} chars, aim 70-160" if desc else "missing")
    report("PASS" if "width=device-width" in m.get("viewport", "") else "FIX ", "Mobile viewport tag",
           m.get("viewport", "missing"))
    report("PASS" if page.html_lang else "WARN", "html lang attribute", page.html_lang or "missing")
    canon = [h for r, h in page.link_rels if "canonical" in r]
    report("PASS" if canon else "WARN", "Canonical link", canon[0] if canon else "missing")
    icons = [h for r, h in page.link_rels if "icon" in r]
    if not icons:
        fav = fetch(f"https://{host}/favicon.ico", max_bytes=1024)
        icons = ["/favicon.ico"] if not fav["error"] else []
    report("PASS" if icons else "FIX ", "Favicon", icons[0] if icons else "missing")
    report("PASS" if page.h1 == 1 else "WARN", "H1 headings", f"{page.h1} found (aim for exactly 1)")
    no_alt = [i["src"] for i in page.images if i["alt"] is None]
    report("PASS" if not no_alt else "WARN", "Images with alt text",
           f"{len(page.images) - len(no_alt)}/{len(page.images)}" + (f", e.g. missing on {no_alt[0][:70]}" if no_alt else ""))

    print("\nSocial sharing")
    report("PASS" if m.get("og:title") else "WARN", "og:title", m.get("og:title", "missing"))
    report("PASS" if m.get("og:image") else "FIX ", "og:image (share preview picture)", m.get("og:image", "missing"))

    print("\nLocal business schema")
    items = flatten_jsonld(page.jsonld)
    if any(i.get("_invalid") for i in items):
        report("FIX ", "JSON-LD", "a JSON-LD block is not valid JSON")
    biz = None
    for i in items:
        types = i.get("@type", [])
        types = [types] if isinstance(types, str) else types
        if any(str(t).lower() in LOCAL_TYPES for t in types):
            biz = i
            break
    if not biz:
        report("FIX ", "LocalBusiness JSON-LD", "not found" + (f" (found types: {', '.join(sorted({str(i.get('@type')) for i in items if not i.get('_invalid')}))})" if items else ""))
    else:
        report("PASS", "LocalBusiness JSON-LD", f"type {biz.get('@type')}")
        for field in ("name", "telephone", "address", "url"):
            val = biz.get(field)
            shown = json.dumps(val)[:80] if val else "missing"
            placeholder = val and "[" in json.dumps(val)
            report("FIX " if (not val or placeholder) else "PASS", f"  schema {field}",
                   shown + (" (still a placeholder)" if placeholder else ""))

    fixes = results.count("FIX ")
    warns = results.count("WARN")
    print(f"\nResult: {results.count('PASS')} pass, {fixes} must fix, {warns} nice to fix")
    sys.exit(1 if fixes else 0)


if __name__ == "__main__":
    main()
