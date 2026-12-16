#!/usr/bin/env python3
"""Run Google PageSpeed Insights (Lighthouse) on one or more URLs.

Prints the four Lighthouse scores, the key speed numbers and the heaviest files
for each URL. Uses the public PageSpeed Insights API: no key is needed for a few
runs, but Google may rate-limit keyless calls. Set PSI_API_KEY to use your own key.

Examples:
  python3 pagespeed.py https://example.com
  python3 pagespeed.py example.com other-site.com --strategy both
  python3 pagespeed.py example.com --json
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
CATEGORIES = ["performance", "accessibility", "best-practices", "seo"]
METRICS = [
    ("largest-contentful-paint", "LCP"),
    ("first-contentful-paint", "FCP"),
    ("total-blocking-time", "TBT"),
    ("cumulative-layout-shift", "CLS"),
    ("speed-index", "Speed Index"),
]


def normalize_url(url):
    url = url.strip()
    return url if re.match(r"^https?://", url, re.I) else "https://" + url


def run_psi(url, strategy, key=None, timeout=120):
    params = [("url", url), ("strategy", strategy)] + [("category", c) for c in CATEGORIES]
    if key:
        params.append(("key", key))
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params),
                                 headers={"User-Agent": "web-agency-skills-pagespeed/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.load(resp), None
    except urllib.error.HTTPError as e:
        try:
            msg = json.load(e).get("error", {}).get("message", "")
        except Exception:
            msg = ""
        hint = (" (Google's shared no-key quota is used up: set PSI_API_KEY to a free key from"
                " https://developers.google.com/speed/docs/insights/v5/get-started)") if e.code == 429 else ""
        return None, f"HTTP {e.code}{hint} {msg}".strip()
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"


def summarize(data, top=5):
    lh = data.get("lighthouseResult", {})
    audits = lh.get("audits", {})
    out = {
        "final_url": lh.get("finalDisplayedUrl") or lh.get("finalUrl"),
        "scores": {c: (round(lh["categories"][c]["score"] * 100) if lh.get("categories", {}).get(c, {}).get("score") is not None else None)
                   for c in CATEGORIES},
        "metrics": {label: audits.get(key, {}).get("displayValue") for key, label in METRICS},
        "total_kb": None,
        "heaviest": [],
    }
    tbw = audits.get("total-byte-weight", {})
    if tbw.get("numericValue") is not None:
        out["total_kb"] = round(tbw["numericValue"] / 1024)
    for item in (tbw.get("details", {}).get("items") or [])[:top]:
        out["heaviest"].append({"url": item.get("url"), "kb": round((item.get("totalBytes") or 0) / 1024)})
    return out


def grade(score):
    if score is None:
        return "  n/a"
    tag = "good" if score >= 90 else "ok" if score >= 50 else "poor"
    return f"{score:>3} ({tag})"


def print_report(url, strategy, s):
    print(f"\n=== {url}  [{strategy}] ===")
    if s.get("final_url") and s["final_url"].rstrip("/") != url.rstrip("/"):
        print(f"Ended up at: {s['final_url']}")
    for c in CATEGORIES:
        print(f"  {c:<15} {grade(s['scores'][c])}")
    print("  " + "  ".join(f"{k}: {v}" for k, v in s["metrics"].items() if v))
    if s["total_kb"] is not None:
        print(f"  Page weight: {s['total_kb']} KB")
    if s["heaviest"]:
        print("  Heaviest files:")
        for h in s["heaviest"]:
            print(f"    {h['kb']:>6} KB  {h['url']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="+", help="one or more site URLs or bare domains")
    ap.add_argument("--strategy", choices=["mobile", "desktop", "both"], default="mobile",
                    help="device to test (default: mobile)")
    ap.add_argument("--top", type=int, default=5, help="how many heaviest files to list (default 5)")
    ap.add_argument("--json", action="store_true", help="print machine-readable JSON instead of text")
    args = ap.parse_args()

    key = os.environ.get("PSI_API_KEY")
    strategies = ["mobile", "desktop"] if args.strategy == "both" else [args.strategy]
    results, failed = [], 0
    for raw in args.urls:
        url = normalize_url(raw)
        for strat in strategies:
            data, err = run_psi(url, strat, key)
            if err:
                failed += 1
                results.append({"url": url, "strategy": strat, "error": err})
                if not args.json:
                    print(f"\n=== {url}  [{strat}] ===\n  FAILED: {err}")
                continue
            s = summarize(data, args.top)
            results.append({"url": url, "strategy": strat, **s})
            if not args.json:
                print_report(url, strat, s)

    if args.json:
        print(json.dumps(results, indent=2))
    elif len(results) > 1:
        print("\nSummary (performance score):")
        for r in results:
            perf = r.get("scores", {}).get("performance") if "error" not in r else None
            print(f"  {grade(perf)}  {r['strategy']:<7} {r['url']}")
    sys.exit(1 if failed == len(results) else 0)


if __name__ == "__main__":
    main()
