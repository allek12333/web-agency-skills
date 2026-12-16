#!/usr/bin/env python3
"""Quick look at a prospect's website: is it real, and how good is it?

For each domain or URL it reports: whether it loads, final address after
redirects, HTTPS, load time and page size, mobile viewport tag, the site
builder it was made with (Wix, GoDaddy, Squarespace, Thryv, Topline Pro,
WordPress and others) when it can tell, the newest copyright year, the
Last-Modified header, whether it links a phone number, and a rough verdict.

The verdict is a starting hint, not the answer: still open the site and look.

Examples:
  python3 site_sniff.py brunos-painting.com
  python3 site_sniff.py https://example.com other-business.com --json
"""
import argparse
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.request

UA = "Mozilla/5.0 (compatible; web-agency-skills-sniffer/1.0)"

BUILDERS = [
    ("Wix", r"wix\.com|_wixCssImports|wixstatic\.com"),
    ("Squarespace", r"squarespace\.com|static1\.squarespace"),
    ("GoDaddy Website Builder", r"godaddy|img1\.wsimg\.com|websites\.godaddy"),
    ("Thryv", r"thryv"),
    ("Topline Pro", r"toplinepro|topline pro"),
    ("Weebly", r"weebly\.com|editmysite\.com"),
    ("Duda", r"dudaone|multiscreensite|dudamobile|cdn-website\.com"),
    ("Webflow", r"webflow\.(?:com|io)|data-wf-page"),
    ("Shopify", r"cdn\.shopify\.com|shopify"),
    ("WordPress", r"wp-content|wp-includes|wordpress"),
    ("Jimdo", r"jimdo"),
    ("Hibu", r"hibu"),
    ("Yodle / Web.com", r"yodle|web\.com"),
    ("Google Business Site", r"business\.site"),
    ("Framer", r"framer\.(?:com|website)|framerusercontent"),
    ("Lovable", r"lovable\.(?:app|dev)|gptengineer"),
]


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    start = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ssl.create_default_context()) as r:
            body = r.read(3_000_000)
            return {"status": r.status, "url": r.geturl(), "headers": {k.lower(): v for k, v in r.headers.items()},
                    "html": body.decode(r.headers.get_content_charset() or "utf-8", "replace"),
                    "kb": round(len(body) / 1024), "seconds": round(time.time() - start, 2), "error": None}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "url": url, "headers": {}, "html": "", "kb": 0,
                "seconds": round(time.time() - start, 2), "error": f"HTTP {e.code}"}
    except Exception as e:
        return {"status": None, "url": url, "headers": {}, "html": "", "kb": 0,
                "seconds": round(time.time() - start, 2), "error": f"{type(e).__name__}: {e}"}


def sniff(target):
    target = target.strip()
    url = target if re.match(r"^https?://", target, re.I) else "https://" + target
    r = fetch(url)
    if r["error"] and url.startswith("https://") and not re.match(r"^https?://", target, re.I):
        r2 = fetch("http://" + target)  # some old sites have no HTTPS at all
        if not r2["error"]:
            r = r2
    out = {"input": target, "loads": not r["error"], "error": r["error"], "final_url": r["url"],
           "https": r["url"].startswith("https://"), "seconds": r["seconds"], "html_kb": r["kb"]}
    if r["error"]:
        out.pop("https", None)
        out.pop("html_kb", None)
        out["verdict"] = "No working site found at this address (check directories and social pages)"
        return out
    html = r["html"]
    low = html.lower()
    gen = re.search(r'<meta[^>]+name=["\']generator["\'][^>]+content=["\']([^"\']+)', html, re.I) or \
        re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']generator', html, re.I)
    builders = [name for name, rx in BUILDERS if re.search(rx, low)]
    if gen:
        out["generator_meta"] = gen.group(1)
    out["builder"] = builders[0] if builders else (gen.group(1) if gen else "custom or unknown")
    if len(builders) > 1:
        out["builder_other_hints"] = builders[1:]
    out["mobile_viewport"] = bool(re.search(r'name=["\']viewport["\'][^>]*width=device-width|width=device-width[^>]*name=["\']viewport', html, re.I))
    title = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    out["title"] = re.sub(r"\s+", " ", title.group(1)).strip()[:120] if title else None
    years = [int(y) for y in re.findall(r"(?:©|&copy;|copyright)\s*(?:\d{4}\s*[-–]\s*)?((?:19|20)\d{2})", html, re.I)]
    out["copyright_year"] = max(years) if years else None
    out["last_modified_header"] = r["headers"].get("last-modified")
    tels = sorted(set(re.findall(r'href=["\']tel:([^"\']+)', html, re.I)))
    out["phone_links"] = tels
    out["has_jsonld_schema"] = "application/ld+json" in low

    # Rough verdict
    weak = []
    if not out["https"]:
        weak.append("no HTTPS")
    if not out["mobile_viewport"]:
        weak.append("not set up for phones")
    if out["copyright_year"] and out["copyright_year"] < time.localtime().tm_year - 2:
        weak.append(f"copyright year {out['copyright_year']}")
    if out["builder"] in ("Thryv", "Topline Pro", "Google Business Site", "Hibu", "Yodle / Web.com", "GoDaddy Website Builder", "Weebly", "Jimdo"):
        weak.append(f"template builder ({out['builder']})")
    if not tels:
        weak.append("no tap-to-call link")
    if r["seconds"] > 4:
        weak.append(f"slow first response ({r['seconds']} s)")
    out["weak_signs"] = weak
    out["verdict"] = ("Weak site: good redesign prospect" if len(weak) >= 2 else
                      "Possibly weak: look closer" if weak else
                      "Looks solid on paper: open it and judge the design")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("targets", nargs="+", help="domains or URLs")
    ap.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = ap.parse_args()
    results = [sniff(t) for t in args.targets]
    if args.json:
        print(json.dumps(results, indent=2))
        return
    for o in results:
        print(f"\n=== {o['input']} ===")
        for k, v in o.items():
            if k in ("input",) or v in (None, [], ""):
                continue
            print(f"  {k.replace('_', ' '):<22} {', '.join(v) if isinstance(v, list) else v}")


if __name__ == "__main__":
    main()
