"""Small shared helpers for the launch-check scripts (Python 3 standard library only)."""
import re
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

USER_AGENT = "Mozilla/5.0 (compatible; web-agency-skills-checker/1.0)"
TIMEOUT = 20


def normalize_url(url):
    """Add https:// when the user typed a bare domain."""
    url = url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "https://" + url
    return url


def fetch(url, method="GET", max_bytes=5_000_000, timeout=TIMEOUT):
    """Fetch a URL. Returns dict: status, final_url, headers, body (str), seconds, error."""
    req = urllib.request.Request(url, method=method, headers={
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
    })
    start = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ssl.create_default_context()) as resp:
            raw = resp.read(max_bytes) if method != "HEAD" else b""
            charset = resp.headers.get_content_charset() or "utf-8"
            return {
                "status": resp.status,
                "final_url": resp.geturl(),
                "headers": {k.lower(): v for k, v in resp.headers.items()},
                "body": raw.decode(charset, errors="replace"),
                "bytes": len(raw),
                "seconds": round(time.time() - start, 2),
                "error": None,
            }
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read(max_bytes).decode("utf-8", errors="replace")
        except Exception:
            pass
        return {"status": e.code, "final_url": e.geturl() or url, "headers": {k.lower(): v for k, v in (e.headers or {}).items()},
                "body": body, "bytes": len(body), "seconds": round(time.time() - start, 2), "error": f"HTTP {e.code}"}
    except Exception as e:  # DNS, TLS, timeout, refused
        return {"status": None, "final_url": url, "headers": {}, "body": "", "bytes": 0,
                "seconds": round(time.time() - start, 2), "error": f"{type(e).__name__}: {e}"}


class PageParser(HTMLParser):
    """Collects links, assets, meta tags, title, JSON-LD blocks, headings and images."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []      # (href, tag)
        self.meta = {}       # name/property -> content
        self.link_rels = []  # (rel, href)
        self.title = ""
        self.jsonld = []
        self.h1 = 0
        self.images = []     # dicts with src, alt
        self._in_title = False
        self._in_jsonld = False
        self._buf = []
        self.html_lang = None

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html":
            self.html_lang = a.get("lang")
        if tag == "a" and a.get("href"):
            self.links.append((a["href"], "a"))
        elif tag in ("img", "script", "iframe", "source", "video", "audio") and a.get("src"):
            self.links.append((a["src"], tag))
        if tag == "img":
            self.images.append({"src": a.get("src", ""), "alt": a.get("alt")})
        if tag == "link" and a.get("href"):
            rel = a.get("rel", "").lower()
            self.link_rels.append((rel, a["href"]))
            if "stylesheet" in rel or "icon" in rel:
                self.links.append((a["href"], "link"))
        if tag == "meta":
            key = (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()
            if key:
                self.meta[key] = a.get("content", "")
            if "charset" in a:
                self.meta["charset"] = a["charset"]
        if tag == "title":
            self._in_title = True
        if tag == "h1":
            self.h1 += 1
        if tag == "script" and "ld+json" in a.get("type", "").lower():
            self._in_jsonld = True
            self._buf = []

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "script" and self._in_jsonld:
            self._in_jsonld = False
            self.jsonld.append("".join(self._buf))

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._in_jsonld:
            self._buf.append(data)


def parse(html):
    p = PageParser()
    try:
        p.feed(html)
    except Exception:
        pass
    return p


def visible_text(html):
    """Rough visible text: strips scripts, styles and tags."""
    html = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html)
    text = re.sub(r"(?s)<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", text)


def same_site(a, b):
    ha = urllib.parse.urlparse(a).hostname or ""
    hb = urllib.parse.urlparse(b).hostname or ""
    return ha.removeprefix("www.") == hb.removeprefix("www.")


def crawl(start_url, max_pages=30):
    """Breadth-first crawl of same-site HTML pages. Yields (url, fetch_result, parser)."""
    start_url = normalize_url(start_url)
    seen, queue, count = set(), [start_url], 0
    while queue and count < max_pages:
        url = queue.pop(0)
        key = url.split("#")[0].rstrip("/")
        if key in seen:
            continue
        seen.add(key)
        res = fetch(url)
        count += 1
        ctype = res["headers"].get("content-type", "")
        if res["error"] or "html" not in ctype.lower():
            yield url, res, None
            continue
        page = parse(res["body"])
        yield url, res, page
        for href, tag in page.links:
            if tag != "a":
                continue
            full = urllib.parse.urljoin(res["final_url"], href).split("#")[0]
            if full.startswith("http") and same_site(full, start_url):
                if full.rstrip("/") not in seen and not re.search(r"\.(pdf|jpe?g|png|gif|webp|svg|zip|mp4|webm)$", full, re.I):
                    queue.append(full)
